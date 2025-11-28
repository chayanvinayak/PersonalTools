using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using UnityEngine;
using UnityEditor;

namespace ITK
{
    [Serializable]
    public class EventList
    {
        public List<EventData> events = new List<EventData>();
    }

    [Serializable]
    public class EventData
    {
        public float Time;
        public string Type;
        public string Data;
        public object DataObject;
    }

    public struct FilteredEvent<T>
    {
        public float Time;
        public T Data;
    }

    public enum RecorderMode
    {
        None,
        Loaded,
        Recording,
        RecordingPaused,
        Playback,
        PlaybackPaused,
    }

    [InspectorHelp("Provides recording and playback capabilities.",
                   "EventRecorder can be used to capture/serialize runtime state into a stream that can be processesed and played back.")]
    public class EventRecorder : MonoBehaviour
    {
        EventList EventList = new EventList();
        Dictionary<string, (Func<string, object> deserialize, Action<object> playback)> typeHandlers = new Dictionary<string, (Func<string, object>, Action<object>)>();
        float startTime;
        float playbackTime;
        bool recordSingleFrame;

        static readonly object writeLock = new object();

        [InspectorProperty]
        public int PlaybackIndex { get; private set; }

        [InspectorProperty]
        public RecorderMode Mode { get; private set; }

        [InspectorProperty]
        public bool IsRecording => Mode == RecorderMode.Recording;

        [InspectorProperty]
        public bool IsPlaying => Mode == RecorderMode.Playback;

        public int Count => EventList.events.Count;

        public float Length => EventList.events.Count > 0 ? EventList.events.Last().Time : 0f;
        public void StartRecording()
        {
            startTime = Time.time;
            EventList = new EventList();
            Mode = RecorderMode.Recording;
            recordSingleFrame = false;
        }

        public void StartRecordingOneFrame()
        {
            StartRecording();
            recordSingleFrame = true;
        }

        public void PauseRecording()
        {
            Mode = RecorderMode.RecordingPaused;
        }
        public void ResumeRecording()
        {
            if (Mode == RecorderMode.RecordingPaused || Mode == RecorderMode.Loaded)
                Mode = RecorderMode.Recording;
            else
                StartRecording();
        }

        public void StopRecording(string path)
        {
            Mode = RecorderMode.Loaded;
            Write(path);
        }

        public void StartPlayback()
        {
            startTime = Time.time;
            playbackTime = 0f;
            PlaybackIndex = 0;
            Mode = RecorderMode.Playback;
        }

        public void PausePlayback()
        {
            Mode = RecorderMode.PlaybackPaused;
        }

        public void ResumePlayback()
        {
            if (Mode == RecorderMode.PlaybackPaused)
                Mode = RecorderMode.Playback;
            else
                StartPlayback();
        }

        public void StopPlayback()
        {
            Mode = RecorderMode.Loaded;
        }

        public void Clear()
        {
            Mode = RecorderMode.None;
            EventList = new EventList();
        }

        private void Update()
        {
            if (IsRecording)
            {
                RecordEvent("Update");
            }
            else if (IsPlaying)
            {
                playbackTime += Time.deltaTime;
                var events = EventList.events;
                while (PlaybackIndex < events.Count && events[PlaybackIndex].Time <= playbackTime)
                {
                    var e = events[PlaybackIndex++];
                    if (typeHandlers.ContainsKey(e.Type) && typeHandlers[e.Type].playback != null)
                    {
                        typeHandlers[e.Type].playback(e.DataObject);
                    }
                }
                if (PlaybackIndex == events.Count)
                {
                    Mode = RecorderMode.Loaded;
                }
            }
        }

        private void LateUpdate()
        {
            if (IsRecording && recordSingleFrame)
            {
                PauseRecording();
            }
        }

        public void AddTypeHandler(string type, Func<string, object> deserialize, Action<object> playback)
        {
            typeHandlers[type] = (deserialize, playback);
        }

        public void RecordEvent(string type, object data = null)
        {
            if (IsRecording)
            {
                var e = new EventData()
                {
                    Time = Time.time - startTime,
                    Type = type,
                    Data = data == null ? null : JsonUtility.ToJson(data),
                    DataObject = data,
                };
                EventList.events.Add(e);
            }
        }

        public void Write(string path)
        {
            if (IsRecording)
            {
                Debug.LogError("Cannot write while recording.");
                return;
            }

            var eventsToWrite = EventList;
            EventList = new EventList();

            Task.Run( () =>
            {
                lock (writeLock)
                {
                    Debug.LogFormat("Writing: {0}", path);
                    using (StreamWriter streamWriter = File.CreateText(path)) {
                        streamWriter.Write(JsonUtility.ToJson(eventsToWrite, true));
                    }
                    Debug.LogFormat("Write complete for: {0}", path);
                }
            });
        }

        public void Read(string path)
        {
            EventList = JsonUtility.FromJson<EventList>(File.ReadAllText(path));
            foreach (var e in EventList.events)
            {
                if (typeHandlers.ContainsKey(e.Type))
                {
                    // transform it from a string to an object
                    e.DataObject = typeHandlers[e.Type].deserialize(e.Data);
                }
            }
            Mode = RecorderMode.Loaded;
        }

        public IEnumerable<EventData> All()
        {
            return EventList.events;
        }

        public IEnumerable<FilteredEvent<T>> Filter<T>(string type) where T : class
        {
            return from e in EventList.events where e.Type == type select new FilteredEvent<T>() { Time = e.Time, Data = e.DataObject as T };
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(EventRecorder))]
        public class Editor : ITKEditor<EventRecorder>
        {
            string RecordingPath = System.IO.Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Desktop), "itk_recording.json");

            public override void OnInspectorGUI()
            {
                base.OnInspectorGUI();
                if (Target == null) return;
                switch (Target.Mode)
                {
                    case RecorderMode.None:
                        RecordingPath = EditorGUILayout.TextField(RecordingPath);
                        if (GUILayout.Button("Load Recording"))
                        {
                            Target.Read(RecordingPath);
                        }
                        if (GUILayout.Button("Start Recording"))
                        {
                            Target.StartRecording();
                        }
                        if (GUILayout.Button("Recording Single Frame"))
                        {
                            Target.StartRecordingOneFrame();
                        }
                        break;
                    case RecorderMode.Recording:
                        GUILayout.Label($"Recorded: {Target.Count} events ({Target.Length} seconds)");
                        EditorUtility.SetDirty(target); // keep displaying stuff
                        if (GUILayout.Button("Pause Recording"))
                        {
                            Target.PauseRecording();
                        }
                        if (GUILayout.Button("Cancel Recording"))
                        {
                            Target.Clear();
                        }
                        break;
                    case RecorderMode.Loaded:
                    case RecorderMode.RecordingPaused:
                        GUILayout.Label($"Recorded: {Target.Count} events ({Target.Length} seconds)");
                        RecordingPath = EditorGUILayout.TextField(RecordingPath);
                        if (GUILayout.Button("Save Recording"))
                        {
                            Target.StopRecording(RecordingPath);
                        }
                        if (GUILayout.Button("Resume Recording"))
                        {
                            Target.ResumeRecording();
                        }
                        if (GUILayout.Button("Play Recording"))
                        {
                            Target.StartPlayback();
                        }
                        if (GUILayout.Button("Clear Recording"))
                        {
                            Target.Clear();
                        }
                        break;
                    case RecorderMode.Playback:
                        GUILayout.Label($"Playing: {Target.PlaybackIndex} / {Target.Count} events");
                        EditorUtility.SetDirty(target); // keep displaying stuff
                        if (GUILayout.Button("Pause Playback"))
                        {
                            Target.PausePlayback();
                        }
                        if (GUILayout.Button("Stop Playback"))
                        {
                            Target.StopPlayback();
                        }
                        break;
                    case RecorderMode.PlaybackPaused:
                        if (GUILayout.Button("Resume Playback"))
                        {
                            Target.ResumePlayback();
                        }
                        if (GUILayout.Button("Stop Playback"))
                        {
                            Target.StopPlayback();
                        }
                        break;
                    default:
                        break;
                }
            }
        }
#endif
    }
}
