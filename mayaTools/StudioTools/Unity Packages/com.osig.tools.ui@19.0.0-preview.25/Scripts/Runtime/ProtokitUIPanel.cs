using ITK;
using UnityEngine;
#if UNITY_EDITOR
using UnityEditor;
#endif

[ExecuteAlways]
[AddComponentMenu("OCUI/Protokit UI Panel")]
public partial class ProtokitUIPanel : RoundedRect {

    [SerializeField] private ITK.ClipModel _cachedClipModel;

    public ITK.ClipModel ClipModel {
        get { return _cachedClipModel; }
        set {

            if (_cachedClipModel) {
                _cachedClipModel.ClipChanged.RemoveListener(OnITKClipChanged);
            }

            _cachedClipModel = value;
            if (value) {
                _cachedClipModel.ClipChanged.AddListener(OnITKClipChanged);
            }

            UpdateMaterialProperties();
        }
    }

    protected override void Init() {
        InteropWithITKClipping();
        base.Init();


    }

    protected override void OnTransformParentChanged() {
        base.OnTransformParentChanged();
        InteropWithITKClipping();
    }

    protected override void UpdateMaterialProperties() {
        if (ClipModel) {
            var clipMaterial =
                CachedClipMaterialProvider.RequestClipMaterialFromCache(ref _cachedClipModel, ref _cachedMaterial);
            var i = 0;
            if (clipMaterial == null) {
                return;
            }
            var discs = ClipModel.WorldClipDiscs;
            if (discs != null) {
                for (; i < discs.Count; ++i) {
                    var plane = discs[i].Plane;
                    Vector4 plane4 = plane.normal;
                    plane4.w = plane.distance;
                    clipMaterial.SetVector(ITK.ClipModel.ClipPlaneNames[i], plane4);
                }
            }
            for (; i < ClipModel.MaxClipPlanes; ++i) {
                var plane4 = new Vector4(0, 1, 0, -10_000_000f);
                clipMaterial.SetVector(ClipModel.ClipPlaneNames[i], plane4); // dummy really far away
            }
            m_Material = clipMaterial;
        }
        else {
            m_Material = _cachedMaterial;
        }
        //base.UpdateMaterialProperties(ref mat);
    }

    private void InteropWithITKClipping() {
        var clipModel = GetComponentInParent<ClipModel>();

        if (clipModel == null) {
            ClipModel = null;
            return;
        }else if (clipModel.transform.gameObject == gameObject) {
            return;
        }
        ClipModel = clipModel;



        /*// If we have a Mask we need to know when the ITK clip planes change so we can invalidate the Mask
        if (GetComponent<Mask>()) {
            var clipModel = GetComponentInParent<ITK.ClipModel>();
            if (clipModel != _cachedClipModel) {
                if (_cachedClipModel) {
                    _cachedClipModel.ClipChanged.RemoveListener(OnITKClipChanged);
                }
                if (clipModel) {
                    clipModel.ClipChanged.AddListener(OnITKClipChanged);
                }
                _cachedClipModel = clipModel;
            }
        } else {
            if (_cachedClipModel) {
                _cachedClipModel.ClipChanged.RemoveListener(OnITKClipChanged);
            }
            _cachedClipModel = null;
        }*/
    }

    private void OnITKClipChanged() {
        UpdateMaterialProperties();
        /*var mask = GetComponent<Mask>();
        if (mask & mask.enabled) {
            // Force the mask to re-calculate.
            // FIXME: this seems like a hack - can we do this more directly?  I tried invalidating it various other ways and this is all I could get to work.
            mask.enabled = false;
            mask.enabled = true;
        }*/
    }

    #region Editor
#if UNITY_EDITOR
    [CanEditMultipleObjects]
    [CustomEditor(typeof(ProtokitUIPanel))]
    public class ProtokitUIPanelEditor : RoundedRectEditor {

        private SerializedProperty colorPresetProp;

        protected override void OnEnable() {
            base.OnEnable();
            drawExtraSettings = true;
            showExtraSettings = true;
        }

        protected override void OnDisable() {
            base.OnDisable();
        }

        public override void OnInspectorGUI() {
            EditorGUI.BeginChangeCheck();

            using (new GUILayout.VerticalScope()) {
                base.OnInspectorGUI();
            }

            if (EditorGUI.EndChangeCheck()) {
                serializedObject.ApplyModifiedProperties();
                foreach (var t in targets) {
                    (t as ProtokitUIPanel).UpdateProperties();
                    EditorUtility.SetDirty(t);
                }
            }
        }
    }
#endif
#endregion
}
