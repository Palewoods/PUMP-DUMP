using UnityEngine;

namespace PumpDump
{
    /// Parcels hung by the ankles from a chain overhead, going round and round until somebody signs for them.
    public class Chain : MonoBehaviour
    {
        const float Speed = 70;
        Vector3[] corners;
        float[] reached; // how far along each corner is
        float gone;

        public static void Put(Transform root, int count, params Vector3[] corners)
        {
            var chain = new GameObject("Chain").AddComponent<Chain>();
            chain.transform.SetParent(root, false);
            chain.corners = corners;
            chain.reached = new float[corners.Length + 1];
            for (var i = 0; i < corners.Length; i++) chain.reached[i + 1] = chain.reached[i] + Vector3.Distance(corners[i], corners[(i + 1) % corners.Length]);
            for (var i = 0; i < count; i++)
            {
                var hook = new GameObject("Hook").transform;
                hook.SetParent(chain.transform, false);
                var parcel = Instantiate(Kit.I.Prop("Parcel"), hook);
                parcel.transform.localRotation = Quaternion.Euler(0, 0, 90) * parcel.transform.rotation;
                parcel.transform.localPosition = Vector3.down * 44;
            }
        }

        /// The place `far` along, and the way it's going there.
        public (Vector3 at, Vector3 way) Along(float far)
        {
            far = Mathf.Repeat(far, reached[^1]);
            var i = 0;
            while (i < corners.Length - 1 && far >= reached[i + 1]) i++;
            var next = corners[(i + 1) % corners.Length];
            return (Vector3.Lerp(corners[i], next, (far - reached[i]) / (reached[i + 1] - reached[i])), (next - corners[i]).normalized);
        }

        void Update()
        {
            gone += Speed * Time.deltaTime;
            for (var i = 0; i < transform.childCount; i++)
            {
                var (at, way) = Along(gone + reached[^1] * i / transform.childCount);
                var t = Time.time * 1.7f + i * 2.4f; // each swings in its own time
                var turn = Quaternion.LookRotation(way) * Quaternion.Euler(5 * Mathf.Sin(t), 90 + 14 * Mathf.Sin(t * 0.4f), 3 * Mathf.Sin(t * 0.7f));
                transform.GetChild(i).SetPositionAndRotation(at, turn);
            }
        }
    }
}
