// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.DataStructures.Inline {

  /// <summary>
  /// The InlineList structure behaves like a normal List, but will not allocate ANY heap memory until
  /// the total number of elements exceeds the default storage amount.  This is very useful when you
  /// expect the total number of elements to be small, or if you expect the list to only contain any
  /// elements under certain conditions, as it can reduce the total number of GC allocations required
  /// to initialize an object.
  ///
  /// When you define an InlineList, you must specify the type of element stored, and also must specify
  /// the amount of inline storage to provide.  The current built-in storage types are x2, x4, and x8,
  /// which provide inline storage for 2, 4 and 8 elements respectively.
  /// </summary>
  public struct InlineList<T, Storage> : IList<T> where Storage : struct, IInlineStorage<T> {

    private Storage _storage;
    private T[] _overflow;

    private int _count;
    public int Count {
      get {
        return _count;
      }
    }

    public bool IsReadOnly {
      get {
        return false;
      }
    }

    public T this[int index] {
      get {
        if (index < 0 || index >= _count) {
          throw new IndexOutOfRangeException($"Index was {index} which is invalid for this list with count {_count}");
        }

        if (index < _storage.Capacity) {
          return _storage[index];
        } else {
          return _overflow[index - _storage.Capacity];
        }
      }
      set {
        if (index < 0 || index >= _count) {
          throw new IndexOutOfRangeException($"Index was {index} which is invalid for this list with count {_count}");
        }

        if (index < _storage.Capacity) {
          _storage[index] = value;
        } else {
          _overflow[index - _storage.Capacity] = value;
        }
      }
    }

    public InlineList(IList<T> collection) {
      _storage = default;
      _overflow = default;
      _count = 0;

      for (int i = 0; i < collection.Count; i++) {
        Add(collection[i]);
      }
    }

    public void Add(T value) {
      int insertionIndex = _count;
      _count++;

      if (insertionIndex < _storage.Capacity) {
        _storage[insertionIndex] = value;
        return;
      }

      insertionIndex -= _storage.Capacity;
      if (_overflow == null) {
        _overflow = new T[_storage.Capacity];
      }

      if (insertionIndex >= _overflow.Length) {
        var newArr = new T[_overflow.Length * 2];
        Array.Copy(_overflow, newArr, _overflow.Length);
        Array.Clear(_overflow, 0, _overflow.Length);
        _overflow = newArr;
      }

      _overflow[insertionIndex] = value;
    }

    public void Clear() {
      if (_overflow != null) {
        int overflowCount = _count - _storage.Capacity;
        if (overflowCount > 0) {
          Array.Clear(_overflow, 0, overflowCount);
        }
      }

      int capacity = _storage.Capacity;
      for (int i = 0; i < capacity; i++) {
        _storage[i] = default;
      }

      _count = 0;
    }

    public bool Contains(T item) {
      return IndexOf(item) >= 0;
    }

    public void CopyTo(T[] array, int arrayIndex) {
      int storageCapacity = _storage.Capacity;
      int storageCount = _count;
      int overflowCount = _count - storageCapacity;

      if (overflowCount > 0) {
        Array.Copy(_overflow, 0, array, arrayIndex + storageCapacity, overflowCount);
        storageCount = storageCapacity;
      }

      for (int i = 0; i < storageCount; i++) {
        array[arrayIndex + i] = _storage[i];
      }
    }

    public int IndexOf(T item) {
      var comparer = EqualityComparer<T>.Default;

      int storageCapacity = _storage.Capacity;
      int storageSearch = _count;
      int overflowSearch = _count - storageCapacity;

      if (overflowSearch > 0) {
        for (int i = 0; i < overflowSearch; i++) {
          if (comparer.Equals(item, _overflow[i])) {
            return i + storageCapacity;
          }
        }

        storageSearch = storageCapacity;
      }

      for (int i = 0; i < storageSearch; i++) {
        if (comparer.Equals(item, _storage[i])) {
          return i;
        }
      }

      return -1;
    }

    public void Insert(int index, T item) {
      _count++;

      int storageCapacity = _storage.Capacity;
      int storageCount = _count;
      int overflowCount = Mathf.Max(0, _count - storageCapacity);

      if (overflowCount > 0) {
        if (_overflow == null) {
          _overflow = new T[storageCapacity];
        }

        if (_overflow.Length < overflowCount) {
          var newArr = new T[_overflow.Length * 2];
          Array.Copy(_overflow, newArr, _overflow.Length);
          Array.Clear(_overflow, 0, _overflow.Length);
          _overflow = newArr;
        }

        storageCount = storageCapacity;
      }

      //If we are inserting into the storage section, do that first
      if (index < storageCapacity) {
        T displaced = _storage[storageCapacity - 1];

        int i = storageCapacity;
        while (true) {
          i--;

          if (i == index) {
            break;
          }

          _storage[i] = _storage[i - 1];
        }

        _storage[index] = item;

        //If the overflow count after the insert would be zero, there is no displaced
        //item that needs to be moved into the overflow buffer
        if (overflowCount == 0) {
          return;
        }

        //But if the overflow count is NOT zero, then there IS a displaced element that
        //gets bumped off the end of the storage buffer and into the overflow array.
        item = displaced;
        index = storageCapacity;
      }

      {
        index -= storageCapacity;

        int i = overflowCount;
        while (true) {
          i--;

          if (i == index) {
            break;
          }

          _overflow[i] = _overflow[i - 1];
        }

        _overflow[index] = item;
      }
    }

    public bool Remove(T item) {
      int index = IndexOf(item);
      if (index < 0) {
        return false;
      }

      RemoveAt(index);
      return true;
    }

    public void RemoveAt(int index) {
      int storageCapacity = _storage.Capacity;
      int storageCount = _count;
      int overflowCount = Mathf.Max(0, _count - storageCapacity);
      _count--;

      if (overflowCount > 0) {
        storageCount = storageCapacity;
      }

      if (index < storageCapacity) {
        for (int i = index + 1; i < storageCount; i++) {
          _storage[i - 1] = _storage[i];
        }

        if (overflowCount == 0) {
          _storage[storageCount - 1] = default;
          return;
        }

        _storage[storageCapacity - 1] = _overflow[0];
        index = storageCapacity;
      }

      {
        index -= storageCapacity;

        for (int i = index + 1; i < overflowCount; i++) {
          _overflow[i - 1] = _overflow[i];
        }

        _overflow[overflowCount] = default;
      }
    }

    public Enumerator GetEnumerator() {
      return new Enumerator(this);
    }

    IEnumerator<T> IEnumerable<T>.GetEnumerator() {
      return GetEnumerator();
    }

    IEnumerator IEnumerable.GetEnumerator() {
      return GetEnumerator();
    }

    public struct Enumerator : IEnumerator<T> {

      private InlineList<T, Storage> _list;
      private int _currentIndex;

      public Enumerator(InlineList<T, Storage> list) {
        _list = list;
        _currentIndex = -1;
      }

      public T Current {
        get {
          if (_currentIndex == -1) {
            return default;
          }
          return _list[_currentIndex];
        }
      }

      object IEnumerator.Current => Current;

      public void Dispose() {
        _list = default;
        _currentIndex = -1;
      }

      public bool MoveNext() {
        _currentIndex++;
        return _currentIndex < _list.Count;
      }

      public void Reset() {
        _currentIndex = 0;
      }
    }
  }
}
