using System.Collections;
using System.Collections.Generic;
using UnityEngine;

[AddComponentMenu("")]
public class ExampleRandomSwapper : MonoBehaviour {

    public float SwapInterval;

    IEnumerator Start() {
        while (true) {
            yield return new WaitForSeconds(SwapInterval);

            int i = Random.Range(1, transform.childCount);
            transform.GetChild(i).SetSiblingIndex(i - 1);
        }
    }

}
