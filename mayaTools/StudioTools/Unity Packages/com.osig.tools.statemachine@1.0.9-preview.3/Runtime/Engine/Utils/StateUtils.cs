// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Linq;
using UnityEngine.Assertions;
using System.Collections.Generic;

namespace OSIG.Tools.StateMachines {

  public static class StateUtils {

    public static string GetFlatDisplayString(string hierarchyString) {
      return hierarchyString.Replace("/", "\u200A\u2215\u200A");
    }

    public static bool Equals(string state, string referenceState, bool matchReferenceAsParent = false) {
      if (matchReferenceAsParent) {
        return IsEqualOrDescendantOf(state, referenceState);
      } else {
        return state == referenceState;
      }
    }

    public static string GetCommonAncestorState(string stateA, string stateB) {
      Assert.IsTrue(IsValidStateName(stateA));
      Assert.IsTrue(IsValidStateName(stateB));

      int length = -1;
      while (true) {
        int indexA = stateA.IndexOf('/', length + 1);
        int indexB = stateB.IndexOf('/', length + 1);

        if (indexA < 0) {
          indexA = stateA.Length;
        }
        if (indexB < 0) {
          indexB = stateB.Length;
        }

        if (indexA != indexB) {
          break;
        }

        if (stateA.Substring(0, indexA) != stateB.Substring(0, indexA)) {
          break;
        }

        length = indexA;

        if (length == stateA.Length || length == stateB.Length) {
          break;
        }
      }

      if (length == -1) {
        return "";
      } else {
        return stateA.Substring(0, length);
      }
    }

    public static string SwitchRoot(string currentState, string newRoot) {
      string[] currentSplit = currentState.Split('/');
      string[] rootSplit = newRoot.Split('/');
      return string.Join("/", rootSplit.Concat(currentSplit.Skip(rootSplit.Length)));
    }

    public static bool TryResolveState(IReadOnlyList<StateDefinition> available, string currentState, ref string targetState, out StateRef resolvedState) {
      //First we simply try to resolve directly
      for (int i = 0; i < available.Count; i++) {
        if (available[i].Name == targetState) {
          resolvedState = available[i];
          return true;
        }
      }

      int minDepth = int.MaxValue;
      int minDepthChild = int.MaxValue;
      StateDefinition youngest = default;
      StateDefinition youngestChild = default;

      string parentState = "";
      if (IsValidStateName(currentState)) {
        parentState = GetParentState(currentState);
      }

      //Then we try to resolve to a child of the current state
      for (int i = 0; i < available.Count; i++) {
        //Looking for any state that ends with the target state
        if (!available[i].Name.EndsWith("/" + targetState)) {
          continue;
        }

        int depth = GetHierarchyDepth(available[i].Name);

        if (IsEqualOrDescendantOf(available[i].Name, parentState)) {
          if (depth < minDepthChild) {
            minDepthChild = depth;
            youngestChild = available[i];
          }
        } else {
          if (depth < minDepth) {
            minDepth = depth;
            youngest = available[i];
          }
        }
      }

      if (minDepthChild != int.MaxValue) {
        resolvedState = youngestChild;
        targetState = youngestChild.Name;
        return true;
      }

      if (minDepth != int.MaxValue) {
        resolvedState = youngest;
        targetState = youngest.Name;
        return true;
      }

      resolvedState = default;
      return false;
    }

    public static string GetLeafStateName(string state) {
      int lastIndex = state.LastIndexOf('/');
      if (lastIndex < 0) {
        return state;
      } else {
        return state.Substring(lastIndex + 1);
      }
    }

    public static bool IsEqualOrDescendantOf(string state, string potentialParent) {
      Assert.IsTrue(IsValidStateName(state));

      //All states are considered to be the children of the empty state
      if (potentialParent == "") {
        return true;
      }

      Assert.IsTrue(IsValidStateName(potentialParent));

      //Early out: if lengths are the same, only possibility is they are
      //           equal, or they are not related
      if (state.Length == potentialParent.Length) {
        return state == potentialParent;
      }

      //Early out: A parent can never have a string longer that a child
      if (potentialParent.Length > state.Length) {
        return false;
      }

      //Parent must be a prefix of any child
      for (int i = 0; i < potentialParent.Length; i++) {
        if (potentialParent[i] != state[i]) {
          return false;
        }
      }

      //Once we know that potentialParent is a prefix, the only thing to check is
      //if the child represents an actual child, or just a sibling with an identical
      //prefix.  Example:
      //  potentalParent = A/B/C
      //  state          = A/B/Check    <- NOT a child of potentialParent
      //  state          = A/B/C/D      <- YES a child of potentialParent
      return state[potentialParent.Length] == '/';
    }

    public static string GetParentState(string stateName) {
      if (!IsValidStateName(stateName)) {
        throw new ArgumentException($"The state name {stateName} is not a valid state name.");
      }

      int indexOfLastSlash = -1;
      for (int i = stateName.Length - 1; i >= 0; i--) {
        if (stateName[i] == '/') {
          indexOfLastSlash = i;
          break;
        }
      }

      //Parent of a root state is the empty state
      if (indexOfLastSlash == -1) {
        return "";
      }

      return stateName.Substring(0, indexOfLastSlash);
    }

    public static string GetRootState(string stateName) {
      if (!IsValidStateName(stateName)) {
        throw new ArgumentException($"The state name {stateName} is not a valid state name.");
      }

      int indexOfFirstSlash = -1;
      for (int i = 0; i < stateName.Length; i++) {
        if (stateName[i] == '/') {
          indexOfFirstSlash = i;
          break;
        }
      }

      //All states with a depth of 0 are their own root
      if (indexOfFirstSlash == -1) {
        return stateName;
      }

      return stateName.Substring(0, indexOfFirstSlash);
    }

    public static bool AnyStateHasChildren(IStateRefContext ctx) {
      if (ctx == null) {
        return false;
      }

      for (int i = 0; i < StateRef.Context.StateCount; i++) {
        string stateName = StateRef.Context.GetStateName(i);

        if (StateUtils.GetHierarchyDepth(stateName) > 0) {
          return true;
        }
      }

      return false;
    }

    /// <summary>
    /// Returns the hierarchy depth of the given state name.  A state with
    /// no hierarchy has a depth of 0.  Examples:
    ///   A         -> Depth = 0
    ///   A/B       -> Depth = 1
    ///   A/B/C     -> Depth = 2
    /// </summary>
    public static int GetHierarchyDepth(string stateName) {
      if (!IsValidStateName(stateName)) {
        throw new ArgumentException($"The state name {stateName} is not a valid state name.");
      }

      int depth = 0;
      for (int i = 0; i < stateName.Length; i++) {
        if (stateName[i] == '/') {
          depth++;
        }
      }

      return depth;
    }

    /// <summary>
    /// Tries to convert the given string to a valid state name.
    /// Will return null if no conversion could be completed.
    /// 
    /// This operation will remove invalid characters, and also make sure
    /// the state represents a valid hierarchy.
    /// 
    /// Examples:
    ///   "MyState%"      ->  "MyState"     Remove invalid tokens
    ///   "My  State"     ->  "My State"    Remove space duplication
    ///   "  My State "   ->  "My State"    Remove leading/trailing whitespace
    ///   "My/State/"     ->  "My/State"    Represent correct hierarchy
    ///   "//My//State//" ->  "My/State"    Represent correct hierarchy
    ///   
    /// </summary>
    public static string TryConvertToValidStateName(string state) {
      string filteredA = new string(state.Where(c => {
        return char.IsLetterOrDigit(c) || "-_/ ".Contains(c);
      }).ToArray()).Trim();

      if (!filteredA.Any(c => char.IsLetterOrDigit(c))) {
        return null;
      }

      string RemoveDuplicates(string text, char spacer) {
        return string.Join(spacer.ToString(), text.Split(new char[] { spacer }, StringSplitOptions.RemoveEmptyEntries));
      }

      string filteredB = RemoveDuplicates(filteredA, ' ');
      string filteredC = RemoveDuplicates(filteredB, '/');

      if (filteredC.Length == 0) {
        return null;
      }

      return filteredC;
    }

    public static bool IsValidStateName(string state) {
      //Must have non-zero length
      if (state.Length == 0) {
        return false;
      }

      //No trailing whitespace or hierarchy tokens
      if (state[0] == ' ' || state[0] == '/' ||
          state[state.Length - 1] == ' ' || state[state.Length - 1] == '/') {
        return false;
      }

      bool hasLetterOrDigit = false;
      char prevChar = '?';
      for (int i = 0; i < state.Length; i++) {
        char c = state[i];

        //States cannot have two consecutive spaces or hierarchy spacers
        if ((c == ' ' || c == '/') && c == prevChar) {
          return false;
        }

        prevChar = c;

        if (char.IsLetterOrDigit(c)) {
          hasLetterOrDigit = true;
          continue;
        }

        //Besides letters and digits, states can have these given
        //characters
        if ("-_/ ".Contains(c)) {
          continue;
        }

        return false;
      }

      //All states must have at least one letter or digit
      if (!hasLetterOrDigit) {
        return false;
      }

      return true;
    }
  }
}
