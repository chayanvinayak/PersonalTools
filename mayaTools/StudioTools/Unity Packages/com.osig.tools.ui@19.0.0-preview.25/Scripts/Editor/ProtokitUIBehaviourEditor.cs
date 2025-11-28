using ITK;
using UnityEditor;
using UnityEngine;
using UnityEngine.Events;
using Debug = UnityEngine.Debug;

namespace ProtoKitUI.Editor {
    [CustomEditor(typeof(ProtokitUIBehaviour))]
    public class ProtokitUIBehaviourEditor : ITKEditor<ProtokitUIBehaviour> {
        private ProtokitUIBehaviour _protokitUIBehaviour;
        private Element _element => _protokitUIBehaviour.Element;
        private ElementManipulationModel _elementManipulationModel => _protokitUIBehaviour.ElementManipulationModel;
        private int _elementEventCount;
        private SerializedProperty _pokeTriggerDepth;
        private SerializedProperty _pokeTriggerDepthHisteresis;
        private ProtokitUIBehaviour _protokitUIButton;

         protected virtual void OnEnable() {
             _protokitUIBehaviour = (ProtokitUIBehaviour) target;
             _elementEventCount = CheckForElementEvents();
            _protokitUIButton = (ProtokitUIBehaviour) target;
            _pokeTriggerDepth = serializedObject.FindProperty(nameof(ProtokitUIBehaviour.TouchSettings.TouchDownDepth));
            _pokeTriggerDepthHisteresis = serializedObject.FindProperty(nameof(ProtokitUIBehaviour.TouchSettings.TouchUpDepth));

        }



        protected virtual void OnSceneGUI() {
            if (_protokitUIButton.TouchSettings && _protokitUIButton.DrawDebug ) {
                DrawDepthGizmo();
            }
        }

        private void DrawDepthGizmo() {
            // Activation
            var unitsContext = _protokitUIButton.UnitsContext;
            var contactDepth = -_protokitUIButton.TouchSettings.ContactDepth.GetMeters(unitsContext);
            var activationDepth = -_protokitUIButton.TouchSettings.TouchDownDepth.GetMeters(unitsContext);
            var compressionDepth = _protokitUIButton.TouchSettings.TouchLimiterDepth.GetMeters(unitsContext);
            var deactivationDepth = -_protokitUIButton.TouchSettings.TouchUpDepth.GetMeters(unitsContext);

            var overallDepth = contactDepth - compressionDepth;

            var handleSize = Mathf.Min(_protokitUIButton.LayoutComponentBase.CurrentSize.x,
                _protokitUIButton.LayoutComponentBase.CurrentSize.y) * 0.25f;
            Handles.matrix = _protokitUIButton.transform.localToWorldMatrix;
            Handles.color = new Color(1, 0, 0, 0.75f);
            Handles.DrawWireDisc(new Vector3(0f, 0f, activationDepth),
                    Vector3.forward, handleSize, 4)
                ;

            Handles.DrawLine(new Vector3(0, 0, contactDepth), new Vector3(0f, 0f, activationDepth), 4f);


            //Deactivation
            Handles.color = new Color(1, 0, 0, 0.75f);
            Handles.DrawSolidDisc(new Vector3(0f, 0f, deactivationDepth),
                    Vector3.forward, handleSize)
                ;



            // TouchDownDepth Limiter

            var rect = _protokitUIButton.LayoutComponentBase.GetRectTransform();
            Vector2 halfRectSize = new Vector2(rect.sizeDelta.x * 0.5f, rect.sizeDelta.y * 0.5f);
            Vector3[] rectangleCorners = {
                new Vector3(-halfRectSize.x, -halfRectSize.y, compressionDepth), // Bottom Left
                new Vector3(halfRectSize.x, -halfRectSize.y, compressionDepth), // Bottom Right
                new Vector3(halfRectSize.x, halfRectSize.y, compressionDepth), // Top Right
                new Vector3(-halfRectSize.x, halfRectSize.y, compressionDepth) // Top Left
            };
            Handles.color = new Color(1f, 0f, 1f, 1f);
            Handles.DrawWireCube(new Vector3(0f, 0f, overallDepth / 2f),
                new Vector3(_protokitUIButton.LayoutComponentBase.CurrentSize.x,
                    _protokitUIButton.LayoutComponentBase.CurrentSize.y, overallDepth));
            Handles.DrawSolidRectangleWithOutline(rectangleCorners, new Color(1f, 0f, 1f, 0.25f), Handles.color);

            Handles.matrix = _protokitUIButton.transform.worldToLocalMatrix;
        }

        public override void OnInspectorGUI() {
            _elementEventCount = CheckForElementEvents();
            if (_elementEventCount > 0) {
                DrawEventMigrationUI();
            }

            base.OnInspectorGUI();
        }

        private void DrawEventMigrationUI() {
            Debug.Log(_elementEventCount);
            if (GUILayout.Button($"Migrate {_elementEventCount} Events")) {
                if (_element.ManipulatorDown.GetPersistentEventCount() > 0) {
                    if (_elementManipulationModel && _elementManipulationModel.ManipulationSettings.ClickOnDown) {
                        MigrateEvent(ref _element.ManipulatorDown, ref _protokitUIBehaviour.WhenClick);
                    }
                    else {
                        MigrateEvent(ref _element.ManipulatorDown, ref _protokitUIBehaviour.WhenPressDown);
                    }
                }

                if (_element.ManipulatorUp.GetPersistentEventCount() > 0) {
                    if (_elementManipulationModel && _elementManipulationModel.ManipulationSettings.ClickOnDown) {
                        MigrateEvent(ref _element.ManipulatorUp, ref _protokitUIBehaviour.WhenPressUp);
                    }
                    else {
                        MigrateEvent(ref _element.ManipulatorUp, ref _protokitUIBehaviour.WhenClick);
                    }
                }

                if (_element.HoverEnter.GetPersistentEventCount() > 0) {
                    MigrateEvent(ref _element.HoverEnter, ref _protokitUIBehaviour.WhenHoverEnter);
                }

                if (_element.HoverExit.GetPersistentEventCount() > 0) {
                    MigrateEvent(ref _element.HoverExit, ref _protokitUIBehaviour.WhenHoverExit);
                }

                if (_elementManipulationModel) {
                    if (_elementManipulationModel.Click.GetPersistentEventCount() > 0) {
                        MigrateEvent(ref _elementManipulationModel.Click, ref _protokitUIBehaviour.WhenClick);
                    }
                }
            }
        }

        private void MigrateEvent<T, F>(ref T from, ref F to) where T : UnityEventBase where F : UnityEventBase {
            Undo.RecordObject(target, "Migrate Events");
            Undo.RecordObject(_element, "Migrate Events");
            serializedObject.ApplyModifiedProperties();
            to.CopyEventFrom(from);
            from = null;
            serializedObject.Update();
        }


        private int CheckForElementEvents() {
            if (!_protokitUIBehaviour.Element) {
                return -1;
            }

            var count = 0;
            if (_element.ManipulatorDown.GetPersistentEventCount() > 0) {
                count++;
            }

            if (_element.ManipulatorUp.GetPersistentEventCount() > 0) {
                count++;
            }

            if (_element.HoverEnter.GetPersistentEventCount() > 0) {
                count++;
            }

            if (_element.HoverExit.GetPersistentEventCount() > 0) {
                count++;
            }

            if (_protokitUIBehaviour.ElementManipulationModel) {
                if (_elementManipulationModel.Click.GetPersistentEventCount() > 0) {
                    count++;
                }
            }

            return count;
        }
    }
}
