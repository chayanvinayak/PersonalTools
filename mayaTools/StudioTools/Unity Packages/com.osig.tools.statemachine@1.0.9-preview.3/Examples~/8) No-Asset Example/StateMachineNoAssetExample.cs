using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using OSIG.Tools.StateMachines;

public class StateMachineNoAssetExample : MonoBehaviour,
  //If you embed a StateMachine inside your own custom MonoBehaviour, be sure to implement
  //this interface.  This interface allows other components to find your state machine, which
  //allows them to work the same way they work with StateMachineBehaviour.
  IStateMachineContainer {

  //In this example we construct a state machine without the use of a Definition asset altogether,
  //so we don't make the state machine even serializable!
  public StateMachine Machine { get; private set; }

  private void Awake() {
    //We construct the actual state machine instance in Awake.
    Machine = new StateMachine();
  }

  private void OnEnable() {
    //We need to provide a default state when creating a state machine.  We then also add the
    //remaining states after creation
    Machine.Create(this, "State 1");
    Machine.AddState("State 2");
    Machine.AddState("State 3");

    //By default a state machine always transitions instantly.  We modify the default
    //transition to be a smooth transition over 1 second.
    Machine.MainLayer.DefaultTransition = InterpolationSettings.Smooth(1.0f);

    //We also create a second animation layer for the position.  You can use different layers
    //to allow different variables to animate with different transitions.  We want our position
    //to have more of a "snappy" curve, so we construct the interpolation settings manually.
    Machine.CreateLayer("Position Layer");
    Machine.GetLayer("Position Layer").DefaultTransition = new InterpolationSettings() {
      Curve = new AnimationCurve(new Keyframe(0, 0), new Keyframe(0.5f, 0.1f), new Keyframe(1f, 1f)),
      Duration = 1.0f,
    };

    //We create a keyframe variable named "Color" that we want to animate the color of our object
    //We assign values to each of the three states.
    Machine.CreateKeyframeVariable<Color>("Color");
    Machine.SetKeyframe("Color", "State 1", Color.green);
    Machine.SetKeyframe("Color", "State 2", Color.blue);
    Machine.SetKeyframe("Color", "State 3", Color.magenta);

    //We also create a keyframe variable named "Position" to animate the position of our object.  We
    //also make sure to place this variable on the "Position Layer" so that it animates with our custom
    //layer animation
    Machine.CreateKeyframeVariable<Vector3>("Position", "Position Layer");
    Machine.SetKeyframe("Position", "State 1", Vector3.zero);
    Machine.SetKeyframe("Position", "State 2", Vector3.right);
    Machine.SetKeyframe("Position", "State 3", Vector3.up);

    //After the variables are created, we bind both of them to our callback methods 
    Machine.Bind<Color>("Color", OnColorChanged);
    Machine.Bind<Vector3>("Position", OnPositionChanged);
  }

  private void OnDisable() {
    //Destroying the machine cleans up all layers, bindings, states, and variables
    Machine.Destroy();
  }

  private void OnColorChanged(Color color) {
    GetComponent<Renderer>().material.color = color;
  }

  private void OnPositionChanged(Vector3 position) {
    transform.position = position;
  }
}
