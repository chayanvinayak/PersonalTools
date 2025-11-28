// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.Layout {

  public struct SliceView<T> : IEnumerable<T> {

    private T[] _children;
    private int _count;

    internal SliceView(T[] children, int count) {
      _children = children;
      _count = count;
    }

    public int Count {
      get {
        return _count;
      }
    }

    public T this[int index] {
      get {
        return _children[index];
      }
    }

    public Enumerator GetEnumerator() {
      return new Enumerator(_children, _count);
    }

    IEnumerator<T> IEnumerable<T>.GetEnumerator() {
      return GetEnumerator();
    }

    IEnumerator IEnumerable.GetEnumerator() {
      return GetEnumerator();
    }

    public struct Enumerator : IEnumerator<T> {

      private T[] _children;
      private int _count;
      private int _nextIndex;

      public T Current { get; private set; }
      object IEnumerator.Current => Current;

      public Enumerator(T[] children, int count) {
        _children = children;
        _count = count;
        _nextIndex = 0;
        Current = default;
      }

      public void Dispose() {
        _children = null;
        _count = 0;
        _nextIndex = 0;
      }

      public bool MoveNext() {
        if (_nextIndex >= _count) {
          return false;
        }

        Current = _children[_nextIndex];
        _nextIndex++;
        return true;
      }

      public void Reset() {
        _nextIndex = 0;
      }
    }
  }
}
