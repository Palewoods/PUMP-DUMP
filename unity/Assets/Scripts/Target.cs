using System.Collections.Generic;
using UnityEngine;

namespace PumpDump
{
    /// What did it. A blast takes people apart, and so does a hard enough shot; a blade or a fire leaves them whole.
    public enum Wound { Shot, Blade, Blast, Burn }

    /// Anything you can hurt: an upright box, `half` its size. They don't block movement.
    public abstract class Target : MonoBehaviour
    {
        public static readonly List<Target> All = new();

        [System.NonSerialized] public Vector3 half;

        public abstract bool Alive { get; }
        /// Its feet.
        public abstract Vector3 Feet { get; }
        public Vector3 Middle => Feet + Vector3.up * half.y;

        /// `direction`: the way the shot was going.
        public abstract void Damage(float amount, Vector3 direction, Wound wound);

        protected virtual void OnEnable() => All.Add(this);
        protected virtual void OnDisable() => All.Remove(this);

        /// How far something flying gets before it runs into anything (infinity if it doesn't), and who, if it's somebody.
        public static float Meet(Vector3 from, Vector3 travel, out Target struck)
        {
            var length = travel.magnitude;
            var stop = World.CastRay(from, travel, out var wall) ? wall.fraction * length : float.PositiveInfinity;
            struck = null;
            foreach (var target in All)
            {
                if (!target.Alive) continue;
                var d = Aim.RayBox(from, travel / length, target.Middle, target.half);
                if (d < 0 || d > length || d >= stop) continue;
                stop = d;
                struck = target;
            }
            return stop;
        }

        /// The nearest point of its box.
        public Vector3 Nearest(Vector3 to) => new Bounds(Middle, half * 2).ClosestPoint(to);
    }

    /// A practice dummy: rocks when hit, bursts, and is back a few seconds later.
    public class Dummy : Target
    {
        const float Full = 100, RespawnTime = 3;

        Transform look;
        Material skin;
        float health = Full, deadFor = -1, flash, rock;

        public override bool Alive => deadFor < 0;
        public override Vector3 Feet => transform.position;

        public static void Spawn(Vector3 feet, Quaternion facing)
        {
            var go = new GameObject("Dummy");
            go.transform.SetPositionAndRotation(feet, facing);
            var dummy = go.AddComponent<Dummy>();
            dummy.half = new Vector3(14, 40, 10);
            dummy.look = Instantiate(Kit.I.dummy, go.transform).transform;
            dummy.skin = dummy.look.GetComponentInChildren<Renderer>().material;
        }

        public override void Damage(float amount, Vector3 direction, Wound wound)
        {
            if (!Alive) return;
            health -= amount;
            flash = 1;
            rock = Mathf.Min(rock + amount * 0.4f, 24);
            if (health > 0) return;
            deadFor = 0;
            look.gameObject.SetActive(false);
            for (var i = 0; i < 6; i++) Fx.I.Smoke(Middle + Random.insideUnitSphere * 20, 34);
            Sfx.At("Thud", Middle);
        }

        void Update()
        {
            flash = Mathf.MoveTowards(flash, 0, Time.deltaTime * 12);
            rock = Mathf.Lerp(rock, 0, 1 - Mathf.Exp(-4 * Time.deltaTime));
            skin.SetColor("_EmissionColor", Color.white * flash);
            look.localRotation = Quaternion.Euler(-rock * Mathf.Cos(Time.time * 16), 0, 0);
            if (Alive) return;
            deadFor += Time.deltaTime;
            if (deadFor < RespawnTime) return;
            deadFor = -1;
            health = Full;
            look.gameObject.SetActive(true);
        }
    }
}
