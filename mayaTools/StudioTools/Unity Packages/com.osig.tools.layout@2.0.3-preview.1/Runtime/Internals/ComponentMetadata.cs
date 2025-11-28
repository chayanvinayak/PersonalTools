// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;

namespace OSIG.Tools.Layout.Internals {

  internal struct ComponentMetadata {
    public int Index;

    public LayoutRoutineDelegate Routine;
    public LayoutRoutineDelegate NonBurstRoutine;

    public string Pass1Label;
    public string Pass2Label;
    public string Pass3Label;
    public string Pass4Label;

    public static int TypeCount => _typeToIndex.Count;

    private static Dictionary<Type, int> _typeToIndex = new Dictionary<Type, int>();
    private static List<ComponentMetadata> _allInfo = new List<ComponentMetadata>();

    public static ComponentMetadata GetMetadata(int index) {
      return _allInfo[index];
    }

    public static ComponentMetadata GetMetadata(OCLayoutComponentBase target) {
      var type = target.GetType();
      if (!_typeToIndex.TryGetValue(type, out int index)) {
        index = _typeToIndex.Count;

        ComponentMetadata info;
        info.Index = index;

        info.Routine = target.GetLayoutRoutine();
        info.NonBurstRoutine = target.GetNonBurstLayoutRoutine();

        info.Pass1Label = type.Name + " Pass 1";
        info.Pass2Label = type.Name + " Pass 2";
        info.Pass3Label = type.Name + " Pass 3";
        info.Pass4Label = type.Name + " Pass 4";

        _allInfo.Add(info);
        _typeToIndex[type] = index;
      }

      return _allInfo[index];
    }
  }
}
