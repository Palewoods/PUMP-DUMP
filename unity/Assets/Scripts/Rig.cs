using System.Collections.Generic;
using UnityEngine;

namespace PumpDump
{
    /// A value that's pulled to where it should be rather than put there: it takes time to get going, and to stop.
    public struct Pull
    {
        public Vector3 at, going;

        /// `quick`: how hard it's pulled. `stiff`: 1 stops dead, less than that goes past it and comes back.
        public Vector3 To(Vector3 there, float quick, float stiff, float dt)
        {
            for (var n = Steps(dt); n > 0; n--)
            {
                var some = dt / Steps(dt);
                going += (quick * quick * (there - at) - 2 * stiff * quick * going) * some;
                at += going * some;
            }
            return at;
        }

        /// A frame that took too long is done a bit at a time, or a stiff one overshoots by more each go and never comes back.
        public static int Steps(float dt) => Mathf.Max(1, Mathf.CeilToInt(dt * 120));
    }

    /// The same for the way something faces.
    public struct Swing
    {
        public Quaternion at;
        /// Radians a second, about each axis.
        public Vector3 going;

        public Quaternion To(Quaternion there, float quick, float stiff, float dt)
        {
            for (int n = Pull.Steps(dt), k = 0; k < n; k++) Nudge(there, quick, stiff, dt / n);
            return at;
        }

        void Nudge(Quaternion there, float quick, float stiff, float dt)
        {
            var left = there * Quaternion.Inverse(at);
            if (left.w < 0) left = new(-left.x, -left.y, -left.z, -left.w);
            left.ToAngleAxis(out var angle, out var axis);
            if (angle > 0.001f) going += quick * quick * angle * Mathf.Deg2Rad * dt * axis;
            going -= 2 * stiff * quick * dt * going;
            var turn = going.magnitude * dt;
            if (turn > 1e-6f) at = Quaternion.AngleAxis(turn * Mathf.Rad2Deg, going) * at;
        }
    }

    /// A body whose bones are put where a scene wants them. Make one before anything else has moved them.
    public class Rig
    {
        public readonly Transform body;
        readonly Dictionary<string, (Transform bone, Quaternion rest, Vector3 at)> bones = new();

        public Rig(Transform body)
        {
            this.body = body;
            foreach (var skin in body.GetComponentsInChildren<SkinnedMeshRenderer>()) skin.updateWhenOffscreen = true;
            var back = Quaternion.Inverse(body.rotation);
            foreach (var bone in body.GetComponentsInChildren<Transform>()) bones[bone.name] = (bone, back * bone.rotation, body.InverseTransformPoint(bone.position));
        }

        public Transform this[string name] => bones[name].bone;
        /// Where a joint was to begin with, in the body's own space.
        public Vector3 Rest(string name) => bones[name].at;
        /// `turn`: how far round it is, in the world, from how it was modelled.
        public void Turn(string name, Quaternion turn) => bones[name].bone.rotation = turn * bones[name].rest;

        /// Two bones that reach `there`, bent towards `bend`, and what's on the end of them.
        public void Reach(string upper, string lower, string end, Vector3 there, Vector3 bend, Quaternion turn)
        {
            Vector3 a = Rest(upper), b = Rest(lower), c = Rest(end), from = bones[upper].bone.position;
            var size = body.lossyScale.x;
            float one = (b - a).magnitude * size, two = (c - b).magnitude * size;
            var way = there - from;
            var far = Mathf.Clamp(way.magnitude, 0.3f * (one + two), 0.998f * (one + two));
            way.Normalize();
            var out_ = Vector3.ProjectOnPlane(bend, way).normalized;
            var along = (one * one - two * two + far * far) / (2 * far);
            var elbow = from + way * along + out_ * Mathf.Sqrt(Mathf.Max(0, one * one - along * along));
            var was = Vector3.ProjectOnPlane(b - a, c - a);
            Quaternion Bent(Vector3 now, Vector3 then) => Quaternion.LookRotation(now, out_) * Quaternion.Inverse(Quaternion.LookRotation(then, was));
            Turn(upper, Bent(elbow - from, b - a));
            // A little further than it goes, it stretches: nobody sees that, and everybody sees a hand that's come off.
            bones[lower].bone.position = elbow;
            Turn(lower, Bent(there - elbow, c - b));
            bones[end].bone.position = there;
            Turn(end, turn);
        }
    }
}
