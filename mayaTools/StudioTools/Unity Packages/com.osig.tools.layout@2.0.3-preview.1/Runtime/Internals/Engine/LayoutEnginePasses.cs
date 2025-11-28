// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

namespace OSIG.Tools.Layout.Engine {
  using Internals;
  using static Unity.Collections.LowLevel.Unsafe.UnsafeUtility;

  public static unsafe class LayoutEnginePasses<LogicT, AttachStructT, AttachLogicT>
      where LogicT : struct, ILayoutLogic<AttachStructT>
      where AttachStructT : struct, IAttachStruct
      where AttachLogicT : struct, IAttachLogic<AttachStructT> {

    public static void Pass1(LayoutEngineData* engineData) {
      for (int i = engineData->CurrChunkPtr->Buffer.Length - 1; i >= 0; i--) {
        LayoutData* data = engineData->CurrChunkPtr->Buffer[i];

        CopyPtrToStructure(data->LogicPtr, out LogicT logic);
        CopyPtrToStructure(data->AttachLogicPtr, out AttachLogicT attachLogic);

        for (int j = 0; j < data->ChildrenCount; j++) {
          var attachStruct = ReadArrayElement<AttachStructT>(data->AttachStructs, j);

          attachLogic.AttachPass1(attachStruct, data->ChildrenMinSizes[j], out data->ChildrenAttachMinSizes[j],
                                                data->ChildrenMaxSizes[j], out data->ChildrenAttachMaxSizes[j]);
        }

        logic.LayoutPass1(new Pass1Data<AttachStructT>() {
          Length = data->ChildrenCount,
          Data = data->GetAttachPtr<AttachStructT>(),
          MinSizes = data->ChildrenMinSizesPtr,
          MaxSizes = data->ChildrenMaxSizesPtr,
          Time = engineData->Time,
          Frame = engineData->Frame
        }, out *data->MinSize, out *data->MaxSize);

        CopyStructureToPtr(ref logic, data->LogicPtr);
        CopyStructureToPtr(ref attachLogic, data->AttachLogicPtr);
      }
    }

    public static void Pass2(LayoutEngineData* engineData) {
      for (int i = 0; i < engineData->CurrChunkPtr->Buffer.Length; i++) {
        LayoutData* data = engineData->CurrChunkPtr->Buffer[i];

        CopyPtrToStructure(data->LogicPtr, out LogicT logic);
        CopyPtrToStructure(data->AttachLogicPtr, out AttachLogicT attachLogic);

        logic.LayoutPass2(new Pass2Data<AttachStructT>() {
          Length = data->ChildrenCount,
          Data = data->GetAttachPtr<AttachStructT>(),
          MinSizes = data->ChildrenMinSizesPtr,
          MaxSizes = data->ChildrenMaxSizesPtr,
          ProposedSizes = data->ChildrenProposedSizesPtr,
          Time = engineData->Time,
          Frame = engineData->Frame
        }, *data->MinSize, *data->MaxSize, *data->ProposedSize);

        *data->PrevProposedSize = *data->ProposedSize;

        for (int j = 0; j < data->ChildrenCount; j++) {
          var attachStruct = ReadArrayElement<AttachStructT>(data->AttachStructs, j);

          attachLogic.AttachPass2(attachStruct, data->ChildrenMinSizes[j], data->ChildrenAttachMinSizes[j],
                                                data->ChildrenMaxSizes[j], data->ChildrenAttachMaxSizes[j],
                                            out data->ChildrenProposedSizes[j], data->ChildrenAttachProposedSizes[j]);

          if (!data->Children[j]->NeedsRebuild &&
              !data->ChildrenProposedSizes[j].Equals(data->PrevChildrenProposedSize[j])) {
            data->Children[j]->NeedsRebuild = true;
            engineData->VisitComponent(data->Children[j]);
          }
        }

        CopyStructureToPtr(ref logic, data->LogicPtr);
        CopyStructureToPtr(ref attachLogic, data->AttachLogicPtr);
      }
    }

    public static void Pass3(LayoutEngineData* engineData) {
      for (int i = engineData->CurrChunkPtr->Buffer.Length - 1; i >= 0; i--) {
        LayoutData* data = engineData->CurrChunkPtr->Buffer[i];

        CopyPtrToStructure(data->LogicPtr, out LogicT logic);
        CopyPtrToStructure(data->AttachLogicPtr, out AttachLogicT attachLogic);

        for (int j = 0; j < data->ChildrenCount; j++) {
          var attachStruct = ReadArrayElement<AttachStructT>(data->AttachStructs, j);

          attachLogic.AttachPass3(attachStruct, data->ChildrenMinSizes[j], data->ChildrenAttachMinSizes[j],
                                                data->ChildrenMaxSizes[j], data->ChildrenAttachMaxSizes[j],
                                                data->ChildrenProposedSizes[j], data->ChildrenAttachProposedSizes[j],
                                                data->ChildrenFinalSizes[j], out data->ChildrenAttachFinalSizes[j]);
        }

        logic.LayoutPass3(new Pass3Data<AttachStructT>() {
          Length = data->ChildrenCount,
          Data = data->GetAttachPtr<AttachStructT>(),
          MinSizes = data->ChildrenMinSizesPtr,
          MaxSizes = data->ChildrenMaxSizesPtr,
          ProposedSizes = data->ChildrenProposedSizesPtr,
          FinalSizes = data->ChildrenFinalSizesPtr,
          Time = engineData->Time,
          Frame = engineData->Frame
        }, *data->MinSize, *data->MaxSize, *data->ProposedSize, out *data->FinalSize);

        CopyStructureToPtr(ref logic, data->LogicPtr);
        CopyStructureToPtr(ref attachLogic, data->AttachLogicPtr);
      }
    }

    public static void Pass4(LayoutEngineData* engineData) {
      for (int i = 0; i < engineData->CurrChunkPtr->Buffer.Length; i++) {
        LayoutData* data = engineData->CurrChunkPtr->Buffer[i];

        CopyPtrToStructure(data->LogicPtr, out LogicT logic);
        CopyPtrToStructure(data->AttachLogicPtr, out AttachLogicT attachLogic);

        logic.LayoutPass4(new Pass4Data<AttachStructT>() {
          Length = data->ChildrenCount,
          Data = data->GetAttachPtr<AttachStructT>(),
          MinSizes = data->ChildrenMinSizesPtr,
          MaxSizes = data->ChildrenMaxSizesPtr,
          ProposedSizes = data->ChildrenProposedSizesPtr,
          FinalSizes = data->ChildrenFinalSizesPtr,
          Transforms = data->ChildrenTransformsPtr,
          Time = engineData->Time,
          Frame = engineData->Frame
        }, *data->MinSize, *data->MaxSize, *data->ProposedSize, *data->FinalSize, ref *data->Transform);

        for (int j = 0; j < data->ChildrenCount; j++) {
          var attachStruct = ReadArrayElement<AttachStructT>(data->AttachStructs, j);

          // The last pass is the only pass where a child component is able to directly mutate the data
          // that is assigned to it by the parent.  This means that due to the lazy evaluation we need
          // to take special precautions.
          //
          // If the attach data simply overwrites the child transform, it will overwrite any custom
          // modifications the child did to its own transform.  If we then _don't_ visit the child due
          // to lazy eval, the layout will not be correct.  Instead, we have the attach data output to
          // a temporary variable here.  The temporary variable is only copied into the child transform
          // if we are going to visit the child, that way we know that we give the child a chance to
          // modify any new transform values.
          LayoutTransform outputTransform;

          attachLogic.AttachPass4(attachStruct, data->ChildrenMinSizes[j], data->ChildrenAttachMinSizes[j],
                                                data->ChildrenMaxSizes[j], data->ChildrenAttachMaxSizes[j],
                                                data->ChildrenProposedSizes[j], data->ChildrenAttachProposedSizes[j],
                                                data->ChildrenFinalSizes[j], data->ChildrenAttachFinalSizes[j],
                                            out outputTransform, data->ChildrenAttachTransforms[j]);

          if (data->Children[j]->NeedsRebuild) {
            data->ChildrenTransforms[j] = outputTransform;
          } else if (!outputTransform.Equals(data->PrevChildrenTransforms[j])) {
            data->Children[j]->NeedsRebuild = true;
            data->ChildrenTransforms[j] = outputTransform;
            data->PrevChildrenTransforms[j] = data->ChildrenTransforms[j];
            engineData->VisitComponent(data->Children[j]);
          }
        }

        CopyStructureToPtr(ref logic, data->LogicPtr);
        CopyStructureToPtr(ref attachLogic, data->AttachLogicPtr);
      }
    }
  }
}
