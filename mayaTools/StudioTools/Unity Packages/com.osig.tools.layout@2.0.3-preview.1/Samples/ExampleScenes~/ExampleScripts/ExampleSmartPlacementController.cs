using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using OSIG.Tools.Units;
using OSIG.Tools.Layout;
using OSIG.Tools.Layout.SmartPlacement;

[AddComponentMenu("")]
public class ExampleSmartPlacementController : MonoBehaviour {

    [Tooltip("The layer mask we use to pick elements to drag around.")]
    public LayerMask ElementMask;

    [Tooltip("The layer mask we use to pick layout surfaces to place elements on.")]
    public LayerMask SurfaceMask;

    //The layout component on the root of the element we are currently grabbing.  If
    //null we are not currently grabbing anything
    private OCLayoutComponentBase _grabbed;

    //The smart placement surface we are currently targeting.  If null we are not currently
    //smart placing the target element
    private ILayoutSmartPlacement _targetSurface;

    //If we are currently smart placing the grabbed element we can use this handle to position it
    private PlacementHandle _handle;

    private Ray MouseRay {
        get {
            return Camera.main.ScreenPointToRay(Input.mousePosition);
        }
    }

    private void Update() {
        if (_grabbed == null) {
            DoPickLogic();
        }

        if (_grabbed != null) {
            DoGrabbedLogic();
        }
    }

    private void DoPickLogic() {
        if (Input.GetKeyDown(KeyCode.Mouse0) && Physics.Raycast(MouseRay, out RaycastHit hitInfo, 100, ElementMask)) {
            //When we hit a collider with our raycast find the animator we will use to move it around.
            _grabbed = hitInfo.collider.GetComponentInParent<OCLayoutAnimator>();

            //Flavor:  We increase the sorting order so that grabbed elements always draw in front of other elements
            _grabbed.GetComponent<Canvas>().sortingOrder++;

            //Once grabbed we move to be our child.  When elements are not on a surface we always make them our child
            _grabbed.transform.SetParent(transform, worldPositionStays: true);
        }
    }

    private void DoGrabbedLogic() {
        //While grabbed we always check to see if the user has released their mouse so we can release our element
        if (!Input.GetKey(KeyCode.Mouse0)) {
            //If we had a valid handle, make sure to end the smart placement first
            if (_handle.IsValid) {
                _handle.EndPlacement();
            }

            //Make sure to decrement the sorting order back to where it was
            _grabbed.GetComponent<Canvas>().sortingOrder--;

            //Clear out the grabbed element, and clear out the current surface (if any)
            _grabbed = null;
            _targetSurface = null;
            return;
        }

        //Hardcoded for demo, our target point is always 10 meters away from the camera
        //because in our demo scene we place the camera 10 meters away from the surfaces
        Vector3 targetPos = MouseRay.GetPoint(10);

        //Do a raycast using the mouse to find a potential surface
        ILayoutSmartPlacement newSurface;
        if (Physics.Raycast(MouseRay, out RaycastHit hit, 100, SurfaceMask)) {
            newSurface = hit.collider?.GetComponentInParent<ILayoutSmartPlacement>();
        } else {
            newSurface = null;
        }

        //If the surface we found is not the same as our current surface, we need to switch surfaces!
        //NOTE that we ALSO switch if the found surface is null
        if (newSurface != _targetSurface) {

            //If the surface we are switching AWAY from is not null, make sure to change our parent
            //and end the smart placement of that previous surface
            if (_targetSurface != null) {
                _grabbed.transform.SetParent(transform, worldPositionStays: true);
                _handle.EndPlacement();
            }

            //If the surface we are switching TO is not null, make sure to change our parent 
            //and START the smart placement for the new surface
            if (newSurface != null) {
                _grabbed.transform.SetParent((newSurface as Component).transform, worldPositionStays: true);
                _handle = newSurface.BeginSmartPlacement(_grabbed);
            }

            _targetSurface = newSurface;
        }

        //For updating the position, if we are smart placing we use the placement handle, otherwise we just
        //set the position directly
        if (_handle.IsValid) {
            _handle.Position = targetPos;
        } else {
            _grabbed.transform.position = targetPos;
        }
    }
}
