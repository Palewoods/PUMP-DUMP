using UnityEngine;

namespace PumpDump
{
    /// What drives the ship. It beats: the top half, then the bottom, and the lamps in it with them.
    public class Engine : MonoBehaviour
    {
        /// As in blender/places.py: how many times life size, and how high its middle is off the floor.
        const float Big = 55, Middle = 200, Beat = 1.5f, Racing = 0.42f, Heard = 1900;
        Transform heart;
        Light glow;
        Vector3 size;
        float since, answer;
        public static Engine I { get; private set; }
        /// From ticking over, 0, to flat out.
        public float Hurry { get; set; }

        /// Somebody's heart went, and so does she.
        public void Answer()
        {
            answer = 1;
            since = Mathf.Lerp(Beat, Racing, Hurry);
        }

        public static void Put(Transform root, Vector3 at)
        {
            var engine = I = new GameObject("Engine").AddComponent<Engine>();
            engine.transform.SetParent(root, false);
            engine.transform.position = at;
            Instantiate(Kit.I.Prop("Engine"), engine.transform);
            engine.heart = Instantiate(Kit.I.Prop("FoundHeart"), engine.transform).transform;
            engine.heart.localPosition = Vector3.up * Middle;
            engine.heart.localScale *= Big;
            engine.size = engine.heart.localScale;
            engine.glow = new GameObject("Glow").AddComponent<Light>();
            engine.glow.transform.SetParent(engine.transform, false);
            engine.glow.transform.localPosition = new(0, 230, -210);
            engine.glow.color = new(1, 0.36f, 0.24f);
            engine.glow.range = 700;
        }

        void Update()
        {
            since += Time.deltaTime;
            answer = Mathf.MoveTowards(answer, 0, Time.deltaTime);
            if (since >= Mathf.Lerp(Beat, Racing, Hurry))
            {
                since = 0;
                var far = Vector3.Distance(Game.I.Player.Eye.position, transform.position);
                if (far < Heard) Sfx.At("Heartbeat", transform.position + Vector3.up * Middle, 1, 0.02f);
                if (far < 600) Game.I.Player.Shake(0.12f + 0.2f * Hurry + 0.25f * answer);
            }
            // Squeezed in at the sides and thrown up a little, twice, the second time harder.
            var quick = Mathf.Lerp(1, 0.66f, Hurry);
            var push = (Bump(since, 0.02f, 0.2f * quick) * 0.5f + Bump(since, 0.24f * quick, 0.34f * quick)) * (1 + 0.5f * Hurry + answer);
            heart.localScale = Vector3.Scale(size, new Vector3(1 - 0.05f * push, 1 + 0.025f * push, 1 - 0.05f * push));
            glow.intensity = Fx.Bright(2.5f + 4 * Hurry + 5 * push);
        }

        static float Bump(float t, float from, float lasts) => t < from || t > from + lasts ? 0 : Mathf.Sin(Mathf.PI * (t - from) / lasts);
    }
}
