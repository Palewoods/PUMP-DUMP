using System.Collections.Generic;
using UnityEngine;

namespace PumpDump
{
    /// One gun's magazine, fire rate and reload.
    public class Gun
    {
        public struct Events
        {
            public bool fired, reloadStarted, reloadHalf, reloadDone;
        }

        /// Trimmed to the magazine on the first tick.
        public int loaded = int.MaxValue;
        /// Seconds into a reload, or negative.
        public float reloading = -1;
        float cooldown;

        public bool Reloading => reloading >= 0;

        public Events Tick(bool trigger, bool reload, int magazine, float interval, float reloadTime, float dt)
        {
            var events = new Events();
            // It may dip just below zero: that leftover time counts towards the next shot, so fire
            // rates come out exact rather than rounded up to whole ticks.
            cooldown = Mathf.Max(cooldown - dt, -dt);
            loaded = Mathf.Min(loaded, magazine);
            if (Reloading)
            {
                var before = reloading;
                reloading += dt;
                events.reloadHalf = before < reloadTime / 2 && reloading >= reloadTime / 2;
                if (reloading >= reloadTime)
                {
                    reloading = -1;
                    loaded = magazine;
                    events.reloadDone = true;
                }
                return events;
            }
            if (cooldown > 1e-4f) return events;
            if (trigger && loaded > 0)
            {
                loaded--;
                cooldown += interval;
                events.fired = true;
            }
            else if (loaded < magazine && (reload || loaded == 0))
            {
                reloading = 0;
                events.reloadStarted = true;
            }
            return events;
        }
    }

    public static class Aim
    {
        /// Aim assist only bends a shot that passes within this many units of a target per degree.
        public const float AssistReach = 10;

        /// `count` pellets evenly filling a cone (a sunflower spiral), turned by `spin` radians.
        public static IEnumerable<Vector3> Pellets(Quaternion look, int count, float spreadDegrees, float spin)
        {
            var reach = Mathf.Tan(spreadDegrees * Mathf.Deg2Rad);
            for (var i = 0; i < count; i++)
            {
                var r = reach * Mathf.Sqrt((i + 0.5f) / count);
                var a = i * 2.399963f + spin;
                yield return (look * new Vector3(r * Mathf.Cos(a), r * Mathf.Sin(a), 1)).normalized;
            }
        }

        /// A shot that would only just miss `middle` turns towards it by `pull` (1 = straight at it).
        /// Returns how far off it was in degrees, or infinity if it's too far off to bend.
        public static float Bend(Vector3 origin, Vector3 direction, Vector3 middle, float assist, float pull, float range, out Vector3 bent)
        {
            bent = direction;
            var to = middle - origin;
            var distance = to.magnitude;
            if (assist <= 0 || distance < 1 || distance > range) return float.PositiveInfinity;
            var angle = Vector3.Angle(direction, to);
            if (angle >= assist || distance * Mathf.Sin(angle * Mathf.Deg2Rad) >= assist * AssistReach) return float.PositiveInfinity;
            bent = Vector3.Slerp(direction, to / distance, pull).normalized;
            return angle;
        }

        /// Distance along a ray (unit direction) to where it enters a box, or negative.
        public static float RayBox(Vector3 origin, Vector3 direction, Vector3 centre, Vector3 half)
        {
            float near = 0, far = float.PositiveInfinity;
            for (var i = 0; i < 3; i++)
            {
                var o = centre[i] - origin[i];
                if (Mathf.Abs(direction[i]) < 1e-8f)
                {
                    if (Mathf.Abs(o) > half[i]) return -1;
                    continue;
                }
                var a = (o - half[i]) / direction[i];
                var b = (o + half[i]) / direction[i];
                near = Mathf.Max(near, Mathf.Min(a, b));
                far = Mathf.Min(far, Mathf.Max(a, b));
            }
            return far >= near ? near : -1;
        }
    }
}
