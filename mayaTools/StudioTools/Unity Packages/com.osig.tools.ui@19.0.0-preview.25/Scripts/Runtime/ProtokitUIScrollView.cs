using UnityEngine;
using ProtoKitUI;
using ITK;
using OSIG.Tools.Layout;
using OSIG.Tools.Units;

[ExecuteAlways]
[RequireComponent(typeof(Element))]
[RequireComponent(typeof(ElementManipulationModel))]
public class ProtokitUIScrollView : ProtokitUIBehaviour, IGrabMovedHandler, IManipulatorEventHandler, IOCLayoutListener {

    #region SERIALIZED PROPERTIES

    [SerializeField]
    [Tooltip("How much the scroll view should scroll each second that the thumbstick is held down.")]
    private OCValue _thumbstickSensitivity = 500.AsPixels();

    [SerializeField]
    private float _thumbstickDeadzone = 0.1f;

    [SerializeField]
    private ManipulationSettings _horizontalScroll;

    [SerializeField]
    private ManipulationSettings _verticalScroll;

    #endregion

    #region PUBLIC API

    public OCLayoutStack LayoutStack {
        get {
            if (_cachedStack == null) {
                _cachedStack = GetComponentInChildren<OCLayoutStack>();
            }

            return _cachedStack;
        }
    }

    #endregion

    #region IMPLEMENTATION

    private OCLayoutStack _cachedStack = null;

    private float _scrollPositionWhenGrabbed = 0f;

    private Element _element;
    private ElementManipulationModel _model;
    private ClipModel _clipModel;

    private Vector3 _originalPosition;

    protected override void OnEnable() {
        base.OnEnable();

        _originalPosition = transform.localPosition;
        _element = GetComponent<Element>();
        _model = GetComponent<ElementManipulationModel>();
        _clipModel = GetComponent<ClipModel>();

        switch (LayoutStack.Direction) {
            case OCLayoutStack.StackDirection.LeftToRight:
            case OCLayoutStack.StackDirection.RightToLeft:
                _model.ManipulationSettings = _horizontalScroll;
                break;
            case OCLayoutStack.StackDirection.TopToBottom:
            case OCLayoutStack.StackDirection.BottomToTop:
                _model.ManipulationSettings = _verticalScroll;
                break;
        }

        _model.IsGrabbedChanged.AddListener(OnGrabbedChanged);
    }

    protected virtual void OnDisable() {
        base.OnDisable();
        _model.IsGrabbedChanged.RemoveListener(OnGrabbedChanged);
    }

    private void OnGrabbedChanged(bool grabbed) {
        Debug.Log("Grabbb");

        if (grabbed) {
            //TODO: bug with ITK prevents this from working properly, just use
            //position that we grabbed OnEnable
            //_originalPosition = transform.localPosition;
            _scrollPositionWhenGrabbed = LayoutStack.GetScrollDistance().GetMeters(UnitsContext);
        }
    }
#if ITK_UI_19
    public void OnGrabMoved(GrabMovedEventArgs eventArgs) {
#else
    void IGrabMovedHandler.OnGrabMoved(ITKEventArgs eventArgsBase) {
        var eventArgs = eventArgsBase as GrabMovedEventArgs;
#endif
        if (eventArgs.Target != _element) return;

        float scrollDelta = 0;

        switch (LayoutStack.Direction) {
            case OCLayoutStack.StackDirection.LeftToRight:
            case OCLayoutStack.StackDirection.RightToLeft:
                scrollDelta = transform.localPosition.x - _originalPosition.x;
                break;
            case OCLayoutStack.StackDirection.TopToBottom:
            case OCLayoutStack.StackDirection.BottomToTop:
                scrollDelta = transform.localPosition.y - _originalPosition.y;
                break;
        }

        switch (LayoutStack.Direction) {
            case OCLayoutStack.StackDirection.LeftToRight:
            case OCLayoutStack.StackDirection.BottomToTop:
                scrollDelta = -scrollDelta;
                break;
        }

        SetScrollDistanceClamped(_scrollPositionWhenGrabbed + scrollDelta);

        //Constrain back to original position, no actual motion allowed
        //of the scroll view itself
        transform.localPosition = _originalPosition;
    }

    void IOCLayoutListener.OnApplyLayout(IOCLayoutComponent layoutComponent) {
        if (_clipModel != null) {
            //Need to cast right now, interface doesn't actually contain all needed fields
            OCLayoutComponentBase asBase = layoutComponent as OCLayoutComponentBase;
            //_clipModel.LocalClipBounds = new Bounds((asBase.CurrentMax + asBase.CurrentMin) * 0.5f + transform.localPosition, asBase.CurrentMax - asBase.CurrentMin);
        }
    }

#if ITK_UI_19_0_1
    void IManipulatorEventHandler.OnManipulatorCancel(ManipulationEventArgs eventArgs) {}
#endif
    void IManipulatorEventHandler.OnManipulatorDown(ManipulationEventArgs eventArgs) { }
    void IManipulatorEventHandler.OnManipulatorUp(ManipulationEventArgs eventArgs) { }

    void IManipulatorEventHandler.OnManipulatorMove(ManipulationEventArgs eventArgs) {
        if (!IsDescendant(eventArgs.Target)) {
            return;
        }
        if (!(eventArgs.Manipulator.Device is XRControllerDevice xrDevice)) {
            return;
        }

        Vector2 scroll2D = xrDevice.Primary2DAxis;
        float scroll1D = 0;
        switch (LayoutStack.Direction) {
            case OCLayoutStack.StackDirection.TopToBottom:
                scroll1D = scroll2D.y;
                break;
            case OCLayoutStack.StackDirection.BottomToTop:
                scroll1D = -scroll2D.y;
                break;
            case OCLayoutStack.StackDirection.LeftToRight:
                scroll1D = scroll2D.x;
                break;
            case OCLayoutStack.StackDirection.RightToLeft:
                scroll1D = -scroll2D.x;
                break;
        }

        if (Mathf.Abs(scroll1D) < _thumbstickDeadzone) {
            return;
        }

        //eventArgs.RequestedCaptureTarget = _element;

        Debug.Log(eventArgs.CanCapture + " : " + eventArgs.Target.name);

        //if (eventArgs.Target != _element) {
        //    return;
        //
        //}
        eventArgs.Handle(EventHandlePolicy.StopBubbling);

        var currDistance = LayoutStack.GetScrollDistance().GetMeters(UnitsContext);
        var scrollDistance = _thumbstickSensitivity.GetMeters(UnitsContext) * scroll1D * Time.deltaTime;
        var newDistance = Mathf.Clamp(currDistance + scrollDistance, 0, LayoutStack.ScrollLength);

        SetScrollDistanceClamped(newDistance);
    }

    private void SetScrollDistanceClamped(float scrollInMeters) {
        scrollInMeters = Mathf.Clamp(scrollInMeters, 0, LayoutStack.ScrollLength);
        var newDistanceWithUnits = scrollInMeters.AsMeters().ConvertUnits(UnitsContext, LayoutStack.GetScrollDistance().Units);
        LayoutStack.SetScrollDistance(newDistanceWithUnits);
    }

    private bool IsDescendant(Element element) {
        if (element == null) {
            return false;
        }

        Transform t = element.transform;
        do {
            if (t.GetComponent<Element>() == _element) {
                return true;
            }

            t = t.parent;
        } while (t != null);
        return false;
    }

    #endregion


}
