using UnityEngine;

namespace PumpDump
{
    /// A rocket: flies (turning towards a target ahead if it seeks), then explodes. The blast hurts
    /// everything near it and throws the player, but never hurts them: a rocket at your feet is a jump.
    public class Rocket : MonoBehaviour
    {
        const float Fuel = 4;
        /// Blasts throw you up a bit more than straight away, so rocket jumps launch rather than skid you.
        const float UpwardBias = 0.35f;

        LauncherTuning tuning;
        Vector3 velocity;
        /// How far off its heading it looks for targets (degrees), and how fast it turns (radians/s).
        float cone, turn, age;

        public static void Launch(Vector3 from, Vector3 direction, LauncherTuning tuning, float cone, float turn)
        {
            var go = Instantiate(Kit.I.rocket, from, Quaternion.LookRotation(direction));
            var light = new GameObject("Glow").AddComponent<Light>();
            light.transform.SetParent(go.transform, false);
            light.transform.localPosition = Vector3.back * 10;
            light.color = new Color(1, 0.6f, 0.25f);
            light.range = 420;
            light.intensity = Fx.Bright(0.8f);
            var rocket = go.AddComponent<Rocket>();
            rocket.tuning = tuning;
            rocket.velocity = direction * tuning.rocketSpeed;
            rocket.cone = cone;
            rocket.turn = turn;
        }

        void FixedUpdate()
        {
            var dt = Time.fixedDeltaTime;
            var from = transform.position;
            if (cone > 0) Seek(from, dt);
            var travel = velocity * dt;
            var length = travel.magnitude;
            var direction = travel / length;

            var stop = World.CastRay(from, travel, out var wall) ? wall.fraction * length : float.PositiveInfinity;
            Target struck = null;
            foreach (var target in Target.All)
            {
                if (!target.Alive) continue;
                var d = Aim.RayBox(from, direction, target.Middle, target.half);
                if (d < 0 || d > length || d >= stop) continue;
                stop = d;
                struck = target;
            }
            age += dt;
            if (struck) struck.Damage(tuning.directDamage, direction, Wound.Blast);
            if (float.IsPositiveInfinity(stop) && age < Fuel)
            {
                transform.position += travel;
                if (age > 0.05f) Fx.I.Smoke(from, 18);
                return;
            }
            Explode(from + direction * Mathf.Min(stop, length));
            Destroy(gameObject);
        }

        void Seek(Vector3 from, float dt)
        {
            var best = cone;
            var towards = Vector3.zero;
            foreach (var target in Target.All)
            {
                if (!target.Alive) continue;
                var to = target.Middle - from;
                var angle = Vector3.Angle(velocity, to);
                if (angle >= best || !World.Clear(from, target.Middle)) continue;
                best = angle;
                towards = to;
            }
            if (towards == Vector3.zero) return;
            velocity = Vector3.RotateTowards(velocity, towards.normalized * velocity.magnitude, turn * dt, 0);
            transform.rotation = Quaternion.LookRotation(velocity);
        }

        void Explode(Vector3 at)
        {
            // Backwards: the damage may take things out of the list.
            for (var i = Target.All.Count - 1; i >= 0; i--)
            {
                var target = Target.All[i];
                if (!target.Alive) continue;
                var near = 1 - Vector3.Distance(at, target.Nearest(at)) / tuning.splashRadius;
                if (near > 0) target.Damage(tuning.splashDamage * near, (target.Middle - at).normalized, Wound.Blast);
            }
            var player = Game.I.Player;
            var middle = player.State.position + Vector3.up * 36;
            var distance = Vector3.Distance(at, middle);
            if (distance < tuning.splashRadius)
            {
                var push = ((middle - at).normalized + Vector3.up * UpwardBias).normalized;
                player.Shove(push * (tuning.knockback * Mathf.Max(1 - distance / tuning.splashRadius, 0.3f)));
            }
            player.Shake(Mathf.Clamp01(1.4f - distance / 900));
            Fx.I.Explosion(at, tuning.splashRadius);
            Sfx.At("Boom", at, 1);
        }
    }
}
