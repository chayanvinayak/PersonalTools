using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using ITK;

namespace FigmaUnity
{
    public class AnimationExtension : MonoBehaviour
    {
        public void OnOff()
        {
            bool state = this.gameObject.activeSelf;
            this.gameObject.SetActive(!state);
        }


        public void Tween_MoveTo(string pos_duration_delay)
        {
            if (!pos_duration_delay.Contains(")"))
            {
                return;
            }
            string[] info = pos_duration_delay.Split('-');
            Vector3 pos = new Vector3(0, 0, 0);
            float duration = 0f;
            float delay = 0f;

            if (info != null)
            {
                string posStr = info[0].Replace("(", "").Replace(")", "");
                //string[] info = pos_info[1].Split('-');
                string[] xyz = posStr.Split(',');

                pos.x = float.Parse(xyz[0]);
                pos.y = float.Parse(xyz[1]);
                pos.z = float.Parse(xyz[2]);

                if (info.Length > 2)
                {
                    delay = float.Parse(info[2]);
                    duration = float.Parse(info[1]);
                }
                else if (info.Length > 1)
                {
                    duration = float.Parse(info[1]);
                }
            }
            Debug.Log(pos);
            Debug.Log(duration);
            var currentPos = this.transform.localPosition;
            Tween<Vector3> tween = new Tween<Vector3>(currentPos, pos, duration, UnityEngine.Vector3.Slerp, (v) => transform.localPosition = v);
            tween.Run(this);
            //this.transform.localPosition = new Vector3(pos.x, pos.y, pos.z);
        }
        public void Tween_Move(string offset_duration_delay)
        {
            string[] info = offset_duration_delay.Split(',');
            float offset = 0f;
            float duration = 0f;
            float delay = 0f;

            if (info != null)
            {
                if (info.Length > 2)
                {
                    delay = float.Parse(info[2]);
                    duration = float.Parse(info[1]);
                    offset = float.Parse(info[0]);

                }
                else if (info.Length > 1)
                {
                    duration = float.Parse(info[1]);
                    offset = float.Parse(info[0]);
                }
                else if (info.Length > 0)
                {
                    offset = float.Parse(info[0]);
                }
            }

            var pos = this.transform.localPosition;
            this.transform.localPosition = new Vector3(pos.x + offset, pos.y, pos.z);
        }

        public void Move_x(float offset)
        {
            var pos = this.transform.localPosition;
            this.transform.localPosition = new Vector3(pos.x + offset, pos.y, pos.z);
        }

        public void Move_y(float offset)
        {
            var pos = this.transform.localPosition;
            this.transform.localPosition = new Vector3(pos.x, pos.y + offset, pos.z);
        }

        public void Move_z(float offset)
        {
            var pos = this.transform.localPosition;
            this.transform.localPosition = new Vector3(pos.x, pos.y, pos.z + offset);
        }

        public void SetLocalPosition(Vector3 pos)
        {
            this.transform.localPosition = pos;
        }
        public void SetWorldPosition(Vector3 pos)
        {
            this.transform.position = pos;
        }

        //public void SetLocalPositionX(float x) {
        //    var pos = this.transform.localPosition;
        //    this.transform.localPosition = new Vector3(x, pos.y, pos.z);
        //}

        //public void SetLocalPositionY(float y) {
        //    var pos = this.transform.localPosition;
        //    this.transform.localPosition = new Vector3(pos.x, y, pos.z);
        //}

        //public void SetLocalPositionZ(float z) {
        //    var pos = this.transform.localPosition;
        //    this.transform.localPosition = new Vector3(pos.x, pos.y, z);
        //}



        //public void SetWorldPositionX(float x) {
        //    var pos = this.transform.position;
        //    this.transform.position = new Vector3(x, pos.y, pos.z);
        //}

        //public void SetWorldPositionY(float y) {
        //    var pos = this.transform.position;
        //    this.transform.position = new Vector3(pos.x, y, pos.z);
        //}

        //public void SetWorldPositionZ(float z) {
        //    var pos = this.transform.position;
        //    this.transform.position = new Vector3(pos.x, pos.y, z);
        //}
        //#endregion

        //#region ROTATION
        //public void SetLocalRotation(Quaternion rot) {
        //    this.transform.localRotation = rot;
        //}

        //public void SetLocalRotation(Vector3 rot) {
        //    this.transform.localEulerAngles = rot;
        //}

        //public void SetLocalRotationX(float x) {
        //    var rot = this.transform.localEulerAngles;
        //    this.transform.localRotation = Quaternion.Euler(x, rot.y, rot.z);
        //}

        //public void SetLocalRotationY(float y) {
        //    var rot = this.transform.localEulerAngles;
        //    this.transform.localRotation = Quaternion.Euler(rot.x, y, rot.z);
        //}

        //public void SetLocalRotationZ(float z) {
        //    var rot = this.transform.localEulerAngles;
        //    this.transform.localRotation = Quaternion.Euler(rot.x, rot.y, z);
        //}

        //public void SetWorldRotation(Quaternion rot) {
        //    this.transform.rotation = rot;
        //}

        //public void SetWorldRotation(Vector3 rot) {
        //    this.transform.eulerAngles = rot;
        //}

        //public void SetWorldRotationnX(float x) {
        //    var rot = this.transform.eulerAngles;
        //    this.transform.rotation = Quaternion.Euler(x, rot.y, rot.z);
        //}

        //public void SetWorldRotationY(float y) {
        //    var rot = this.transform.eulerAngles;
        //    this.transform.rotation = Quaternion.Euler(rot.x, y, rot.z);
        //}

        //public void SetWorldRotationZ(float z) {
        //    var rot = this.transform.eulerAngles;
        //    this.transform.rotation = Quaternion.Euler(rot.x, rot.y, z);
        //}
        //#endregion

        //#region SCALE
        //public void SetScale(Vector3 scale) {
        //    this.transform.localScale = scale;
        //}

        //public void SetScaleX(float x) {
        //    var s = this.transform.localScale;
        //    this.transform.localScale = new Vector3(x, s.y, s.z);
        //}

        //public void SetScaleY(float y) {
        //    var s = this.transform.localScale;
        //    this.transform.localScale = new Vector3(s.x, y, s.z);
        //}

        //public void SetScaleZ(float z) {
        //    var s = this.transform.localScale;
        //    this.transform.localScale = new Vector3(s.x, s.y, z);
        //}
        //#endregion
    }

}