// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.StateMachines {

  [Serializable]
  public struct Transition {

    public string FromState;
    public string ToState;

    public int FromStateAge;
    public int ToStateAge;

    public float Progress;

    public float StartTime;
    public InterpolationSettings Settings;

    public Transition(string fromState, string toState, int fromStateAge, int toStateAge, InterpolationSettings settings) {
      FromState = fromState;
      FromStateAge = fromStateAge;

      ToState = toState;
      ToStateAge = toStateAge;

      Progress = 0.0f;
      StartTime = Time.time;

      Settings = settings;
    }
  }
}
