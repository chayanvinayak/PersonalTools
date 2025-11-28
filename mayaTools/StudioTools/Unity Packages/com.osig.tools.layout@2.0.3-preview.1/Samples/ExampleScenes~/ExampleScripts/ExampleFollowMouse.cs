using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using OSIG.Tools.Layout;

[AddComponentMenu("")]
public class ExampleFollowMouse : MonoBehaviour {

    void Update() {
        //We want to start a new animation whenever the user clicks, so that the element smoothly animates to the
        //new position.  We can do this easily, simply call StartAnimation before positioning the element and it
        //will smoothly animate to the new state.  Animations do not need to be stopped, they are stopped automatically
        //when they are complete
        if (Input.GetKeyDown(KeyCode.Mouse0)) {
            GetComponent<OCLayoutAnimator>().StartAnimation();
        }

        if (Input.GetKey(KeyCode.Mouse0)) {
            transform.position = Camera.main.ScreenToWorldPoint(new Vector3(Input.mousePosition.x, Input.mousePosition.y, 10));
        }
    }
}
