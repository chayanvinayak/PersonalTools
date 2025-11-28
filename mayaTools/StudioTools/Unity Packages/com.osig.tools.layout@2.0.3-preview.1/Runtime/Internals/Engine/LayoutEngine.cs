// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

// If defined, the layout engine will only update components that have been marked as dirty.  This can 
// yield a significant performance boost, but relies on components being correctly marked as dirty when they
// change.  If you suspect that dirty calculations might be the result of a bug, you can uncommend this line
// to force the layout engine to always update every component every frame.
//#define OSIG_LAYOUT_DISABLE_LAZY_EVAL
//#define OSIG_LAYOUT_DISABLE_BURST
//#define DEEP_LOGGING

using System;
using UnityEngine;
using UnityEngine.Profiling;
using Unity.Jobs;
using Unity.Burst;
using Unity.Collections.LowLevel.Unsafe;

namespace OSIG.Tools.Layout.Engine {
  using Internals;

  internal static unsafe class LayoutEngine {

    /// <summary>
    /// This method performs the layout algorithm on a given component, treating it as a root component.
    /// This will update all descendant components as well.
    /// </summary>
    public static void ApplyLayout(OCLayoutComponentBase root) {
      LayoutEngineData data = new LayoutEngineData(root.DataPtr);
      LayoutRoutineArgs args = new LayoutRoutineArgs() {
        Data = &data
      };

#if DEEP_LOGGING
      Debug.Log("###### BEGIN LAYOUT ######");
#endif

      try {
        root.DataPtr->Parent = data.MockDataPtr;
        root.DataPtr->IndexInParent = 0;
        root.DataPtr->NeedsRebuild = true;

        new BuildInitialChunksJob() {
          Args = &data
        }.
#if DEEP_LOGGING
        Execute();
#else
        Run();
#endif

#if DEEP_LOGGING
        {
          string message = "Built " + data.ChunkCount + " chunks:";
          for (int i = 0; i < data.ChunkCount; i++) {
            message = message + $"\n   Chunk[{i}] with length: {data.Chunks[i].Buffer.Length} and type index: {data.Chunks[i].TypeIndex}";
          }
          Debug.Log(message);
        }
#endif

        Profiler.BeginSample("Layout Routine");
        ExecutePass1(ref data, ref args);
        ExecutePass2(ref data, ref args);
        ExecutePass3(ref data, ref args);
        ExecutePass4(ref data, ref args, root);
        Profiler.EndSample();

        Profiler.BeginSample("Update Modified Components");
        UpdateModifiedLayoutComponents(root, ShouldConsiderAllComponentsModified);
        Profiler.EndSample();
      } catch (InvalidLayoutDataException) {
        Debug.LogError("Could not complete layout pass due to corrupted layout data.");
      } catch (Exception e) {
        Debug.LogException(e);
      }

      root.DataPtr->Parent = null;
      root.DataPtr->IndexInParent = 0;

      data.Dispose();

#if DEEP_LOGGING
      Debug.Log("###### END LAYOUT ######");
#endif
    }

    private static bool ShouldConsiderAllComponentsModified {
      get {
#if UNITY_EDITOR
        if (!Application.isPlaying) {
          return true;
        } else
#endif
                {
          return false;
        }
      }
    }

#if !OSIG_LAYOUT_DISABLE_BURST
#if LAYOUT_BURST_PRESENT
    [BurstCompile]
#endif
#endif
    private struct BuildInitialChunksJob : IJob {

      [NativeDisableUnsafePtrRestriction]
      public LayoutEngineData* Args;

      public void Execute() {
        Args->AccumulateComponent(Args->RootDataPtr);

        while (true) {
          if (!Args->TryBuildChunk()) {
            break;
          }

          Args->CurrChunkIndex = Args->ChunkCount - 1;

          for (int i = 0; i < Args->CurrChunkPtr->Buffer.Length; i++) {
            LayoutData* component = Args->CurrChunkPtr->Buffer.Buffer[i];
            for (int j = 0; j < component->ChildrenCount; j++) {
#if OSIG_LAYOUT_DISABLE_LAZY_EVAL
              component->Children[j]->NeedsRebuild = true;
#endif
              if (component->Children[j]->NeedsRebuild) {

                Args->VisitComponent(component->Children[j]);
              }
            }
          }
        }
      }
    }

    private static void ExecutePass1(ref LayoutEngineData data, ref LayoutRoutineArgs args) {
      Profiler.BeginSample("Pass 1");

      data.CurrPass = LayoutPassIndex.Pass1;

      for (data.CurrChunkIndex = data.ChunkCount - 1; data.CurrChunkIndex >= 0; data.CurrChunkIndex--) {
        var metadata = ComponentMetadata.GetMetadata(data.CurrChunkPtr->TypeIndex);

        Profiler.BeginSample(metadata.Pass1Label);

#if OSIG_LAYOUT_DISABLE_BURST
        metadata.NonBurstRoutine.Invoke(args);
#else
        metadata.Routine.Invoke(args);
#endif

        Profiler.EndSample();
      }

      Profiler.EndSample();
    }

    private static void ExecutePass2(ref LayoutEngineData data, ref LayoutRoutineArgs args) {
      Profiler.BeginSample("Pass 2");

      data.MockDataPtr->ChildrenProposedSizes[0] = data.MockDataPtr->ChildrenMaxSizes[0];

      data.CurrPass = LayoutPassIndex.Pass2;
      for (data.CurrChunkIndex = 0; data.CurrChunkIndex < data.ChunkCount; data.CurrChunkIndex++) {
        var metadata = ComponentMetadata.GetMetadata(data.CurrChunkPtr->TypeIndex);

        Profiler.BeginSample(metadata.Pass2Label);

#if OSIG_LAYOUT_DISABLE_BURST
        metadata.NonBurstRoutine.Invoke(args);
#else
        metadata.Routine.Invoke(args);
#endif

        if (data.CurrChunkIndex == data.ChunkCount - 1) {
          data.TryBuildChunk();
        }

        Profiler.EndSample();
      }

      Profiler.EndSample();
    }

    private static void ExecutePass3(ref LayoutEngineData data, ref LayoutRoutineArgs args) {
      Profiler.BeginSample("Pass 3");

      data.CurrPass = LayoutPassIndex.Pass3;
      for (data.CurrChunkIndex = data.ChunkCount - 1; data.CurrChunkIndex >= 0; data.CurrChunkIndex--) {
        var metadata = ComponentMetadata.GetMetadata(data.CurrChunkPtr->TypeIndex);

        Profiler.BeginSample(metadata.Pass3Label);

#if OSIG_LAYOUT_DISABLE_BURST
        metadata.NonBurstRoutine.Invoke(args);
#else
        metadata.Routine.Invoke(args);
#endif

        Profiler.EndSample();
      }

      Profiler.EndSample();
    }

    private static void ExecutePass4(ref LayoutEngineData data, ref LayoutRoutineArgs args, OCLayoutComponentBase root) {
      Profiler.BeginSample("Pass 4");

      var rt = root.GetRectTransform();
      if (rt != null) {
        Vector3 min, max;
        min.x = Mathf.LerpUnclamped(0, -data.MockDataPtr->ChildrenFinalSizes[0].x, rt.pivot.x);
        min.y = Mathf.LerpUnclamped(0, -data.MockDataPtr->ChildrenFinalSizes[0].y, rt.pivot.y);
        min.z = -data.MockDataPtr->ChildrenFinalSizes[0].z * 0.5f;

        max.x = Mathf.LerpUnclamped(data.MockDataPtr->ChildrenFinalSizes[0].x, 0, rt.pivot.x);
        max.y = Mathf.LerpUnclamped(data.MockDataPtr->ChildrenFinalSizes[0].y, 0, rt.pivot.y);
        max.z = data.MockDataPtr->ChildrenFinalSizes[0].z * 0.5f;

        data.MockDataPtr->ChildrenTransforms[0] = new LayoutTransform() {
          LocalPosition = root.transform.localPosition,
          MinCorner = root.transform.localPosition + min,
          MaxCorner = root.transform.localPosition + max
        };
      } else {
        data.MockDataPtr->ChildrenTransforms[0] = new LayoutTransform() {
          LocalPosition = root.transform.localPosition,
          MinCorner = root.transform.localPosition - data.MockDataPtr->ChildrenFinalSizes[0] * 0.5f,
          MaxCorner = root.transform.localPosition + data.MockDataPtr->ChildrenFinalSizes[0] * 0.5f
        };
      }

      data.CurrPass = LayoutPassIndex.Pass4;
      for (data.CurrChunkIndex = 0; data.CurrChunkIndex < data.ChunkCount; data.CurrChunkIndex++) {
        var metadata = ComponentMetadata.GetMetadata(data.CurrChunkPtr->TypeIndex);

        Profiler.BeginSample(metadata.Pass4Label);

#if OSIG_LAYOUT_DISABLE_BURST
        metadata.NonBurstRoutine.Invoke(args);
#else
        metadata.Routine.Invoke(args);
#endif

        if (data.CurrChunkIndex == data.ChunkCount - 1) {
          data.TryBuildChunk();
        }

        Profiler.EndSample();
      }

      Profiler.EndSample();
    }

    private static void UpdateModifiedLayoutComponents(OCLayoutComponentBase target, bool updateAllComponents) {
      bool needsRebuild = target.DataPtr->NeedsRebuild;

      if (needsRebuild) {
        target.DataPtr->NeedsRebuild = false;
        target.UpdateDebugData();

        //Make sure all children receive layout updates
        if (target.ShouldPropagateLayoutUpdatesToDescendants) {
          updateAllComponents = true;
        }
      }

#if !OSIG_LAYOUT_DISABLE_LAZY_EVAL
      if (!updateAllComponents && !needsRebuild) {
        return;
      }
#endif

      target.OnLayoutUpdate();

      var count = target.ChildrenCount;
      var children = target.ChildrenArray;
      for (int i = 0; i < count; i++) {
        UpdateModifiedLayoutComponents(children[i], updateAllComponents);
      }
    }
  }
}
