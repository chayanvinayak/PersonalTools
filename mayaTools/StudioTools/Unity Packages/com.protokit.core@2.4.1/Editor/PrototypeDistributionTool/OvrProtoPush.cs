// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.IO;
using System.Collections.Generic;
using System.Collections.Concurrent;
using UnityEngine;
using UnityEditor;
using System.Diagnostics;
using System.Text.RegularExpressions;
using System.Threading.Tasks;

namespace Protokit.Core.PrototypeDistribution {

  public class OvrProtoPush : ScriptableObject {

    #region API

    public UploadState State { get; private set; } = UploadState.Idle;
    public string Token { get; private set; } = null;
    public string Url { get; private set; } = null;
    public bool IsMissingPermissions { get; private set; } = false;

    public event Action<ConsoleLine> OnOutputLine;
    public event Action OnUploadFinished;

    public List<ConsoleLine> Lines = new List<ConsoleLine>();

    public void PumpEvents() {
      while (true) {
        if (!_eventQueue.TryDequeue(out object eventObj)) {
          break;
        }

        if (eventObj is ConsoleLine line) {
          if (line.IsError) {
            _hasAnyErrors = true;
          } else {
            var tokenMatch = TOKEN_REGEX.Match(line.Text);
            if (tokenMatch.Success && tokenMatch.Groups.Count >= 2) {
              //Redact token from output logs
              line.Text = "Using Access Token: <<<REDACTED>>>";
              Token = tokenMatch.Groups[1].Value;
            }

            //For now binary is outputting incorrect urls, manually patch them to use
            //the correct prefix until new binaries are provided
            line.Text = line.Text.Replace(INVALID_URL_PREFIX, VALID_URL_PREFIX);

            var urlMatch = URL_REGEX.Match(line.Text);
            if (urlMatch.Success) {
              Url = urlMatch.Value;
            }
          }

          Lines.Add(line);
          if (OnOutputLine != null) {
            OnOutputLine(line);
          }
        } else if (eventObj is ProcessCompleteEvent) {
          if (_process == null || _process.ExitCode != 0 || _hasAnyErrors) {
            State = UploadState.Error;
          } else {
            State = UploadState.Success;
          }

          if (OnUploadFinished != null) {
            OnUploadFinished();
          }
        } else {
          UnityEngine.Debug.Log($"Unexpected event object {eventObj}");
        }
      }
    }

    public void Upload(DistributionAsset asset, string username, string password) {
      password = password.Replace("\\", "\\\\");
      password = password.Replace("\"", "\\\"");

      UploadInternal(asset, $"--email=\"{username}\" --password=\"{password}\"");
    }

    public void Upload(DistributionAsset asset, string token) {
      UploadInternal(asset, $"--token={token}");
    }

    public struct ConsoleLine {
      public string Text;
      public bool IsError;
    }

    public enum UploadState {
      Idle,
      Uploading,
      Success,
      Error
    }

    #endregion

    #region IMPLEMENTATION

    private const string INVALID_URL_PREFIX = "our.intern.facebook.com";
    private const string VALID_URL_PREFIX = "internalfb.com";
    private static readonly Regex TOKEN_REGEX = new Regex(@"Using Access Token: (\w*)");
    private static readonly Regex URL_REGEX = new Regex(@".*internalfb.com/intern/oculus/get-app/\d*");

    public bool IsExecutableInPackage {
      get {
        var monoScript = MonoScript.FromScriptableObject(this);
        var directory = AssetDatabase.GetAssetPath(monoScript);
        return directory.ToLower().StartsWith("packages");
      }
    }

    public string ExeLocalFolder {
      get {
        return Path.Combine("Editor", "PrototypeDistributionTool", "Binaries");
      }
    }

    private Process _process;

    private bool _hasAnyErrors = false;

    private ConcurrentQueue<object> _eventQueue = new ConcurrentQueue<object>();

    private async void UploadInternal(DistributionAsset asset, string credentials) {
      try {
        if (State == UploadState.Uploading) {
          throw new InvalidOperationException();
        }

        if (Application.platform != RuntimePlatform.WindowsEditor && Application.platform != RuntimePlatform.OSXEditor) {
          throw new PlatformNotSupportedException("The distribution tool is not supported on this platform.");
        }

        Token = null;
        Url = null;
        State = UploadState.Uploading;
        IsMissingPermissions = false;
        _hasAnyErrors = false;

        var process = await CreateUploaderProcess(asset, credentials);

        _eventQueue.Enqueue(new ConsoleLine() {
          Text = "Beginning upload process..."
        });

        process.Start();
        process.BeginOutputReadLine();
        process.BeginErrorReadLine();

        _process = process;

        while (!_process.HasExited) {
          await Task.Delay(100);
        }
      } catch (Exception e) {
        _eventQueue.Enqueue(new ConsoleLine() {
          Text = e.ToString().Replace(credentials, "<<<CREDENTIALS>>>"),
          IsError = true
        });
      } finally {
        _eventQueue.Enqueue(new ProcessCompleteEvent());
      }
    }

    private async Task<Process> CreateUploaderProcess(DistributionAsset asset, string credentials) {
      Process process = new Process();
      process.StartInfo.UseShellExecute = false;
      process.StartInfo.CreateNoWindow = true;
      process.StartInfo.WindowStyle = ProcessWindowStyle.Hidden;

      List<string> args = new List<string>();
      args.Add(credentials);
      if (!string.IsNullOrEmpty(asset.Description)) {
        args.Add($"--description=\"{asset.Description}\"");
      }
      args.Add($"\"{asset.Title}\"");
      args.Add($"\"{asset.ExecutablePath}\"");

      process.StartInfo.Arguments = string.Join(" ", args);

      process.StartInfo.RedirectStandardOutput = true;
      process.StartInfo.RedirectStandardError = true;

      process.OutputDataReceived += (sender, arg) => {
        if (arg.Data != null) {
          _eventQueue.Enqueue(new ConsoleLine() {
            Text = arg.Data,
            IsError = false
          });
        }
      };

      process.ErrorDataReceived += (sender, arg) => {
        if (arg.Data != null) {
          _eventQueue.Enqueue(new ConsoleLine() {
            Text = arg.Data,
            IsError = true
          });
        }
      };

      _eventQueue.Enqueue(new ConsoleLine() {
        Text = "Downloading proto-push executable..."
      });

      process.StartInfo.FileName = await GetProtoPushFile();
      if (string.IsNullOrEmpty(process.StartInfo.FileName)) {
        throw new InvalidOperationException("Could not download executable file, make sure you are connected to the internet.");
      }

      _eventQueue.Enqueue(new ConsoleLine() {
        Text = $"Executable located at {process.StartInfo.FileName}"
      });

      return process;
    }

    private async Task<string> GetProtoPushFile() {
      string filename = "";
      string downloadUrl = "";

      switch (Application.platform) {
        case RuntimePlatform.WindowsEditor:
          filename = "ovr-proto-push.exe";
          downloadUrl = "https://www.oculus.com/x2asset/e0a7f7f91a8633f93b1b2fa2ffba6a3f/ovr-proto-push.exe";
          break;
        case RuntimePlatform.OSXEditor:
          filename = "ovr-proto-push";
          downloadUrl = "https://www.oculus.com/x2asset/8dca2a6f25ba99dbe807e5ce1b234c9a/ovr-proto-push";
          break;
      }

      int prevPercent = 0;
      string filePath = await RemoteFile.Get(filename, downloadUrl, RemoteFile.RefreshFrequency.Never, p => {
        int newPercent = (int)(10 * p) * 10;
        if (newPercent != prevPercent) {
          prevPercent = newPercent;
          _eventQueue.Enqueue(new ConsoleLine() {
            Text = $"Downloading executable: {newPercent}%",
          });
        }
      });

      if (string.IsNullOrEmpty(filePath)) {
        return filePath;
      }

      //Make sure to mark the file as executable when on Mac
      if (Application.platform == RuntimePlatform.OSXEditor) {
        Process.Start("chmod", $"+x \"{filePath}\"").WaitForExit();
      }

      return filePath;
    }

    private struct ProcessCompleteEvent { }
    #endregion
  }
}
