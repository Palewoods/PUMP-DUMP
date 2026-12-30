using UnityEngine;

namespace PumpDump
{
    /// What the harpoon gun fires, on a line: whoever it hits and doesn't kill is hauled over to you. In a wall it stays where it is.
    public class Harpoon : MonoBehaviour
    {
        const int Bits = 24;
        const float Speed = 4200, Fall = 260, Life = 2, Stuck = 6, Slack = 0.45f, Haul = 900, Lift = 150;

        Vector3 velocity;
        float damage, left = Life, line = 0.7f;
        bool landed;
        LineRenderer rope;

        public static void Launch(Vector3 from, Vector3 way, float damage)
        {
            var iron = Instantiate(Kit.I.Prop("HarpoonShot"), from, Quaternion.LookRotation(way)).AddComponent<Harpoon>();
            (iron.velocity, iron.damage) = (way * Speed, damage);
            iron.rope = new GameObject("Line").AddComponent<LineRenderer>();
            iron.rope.transform.SetParent(iron.transform);
            iron.rope.sharedMaterial = Kit.I.paper;
            iron.rope.startColor = iron.rope.endColor = new Color(0.62f, 0.2f, 0.05f);
            iron.rope.widthCurve = AnimationCurve.Linear(0, 0.25f, 1, 1.4f); // the near end's right by your eye
            iron.rope.positionCount = Bits + 1;
            iron.rope.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            iron.LateUpdate();
        }

        void FixedUpdate()
        {
            var dt = Time.fixedDeltaTime;
            left -= dt;
            line -= dt;
            if (left <= 0)
            {
                Destroy(gameObject);
                return;
            }
            if (landed) return;
            velocity += Vector3.down * (Fall * dt);
            var travel = velocity * dt;
            var stop = Target.Meet(transform.position, travel, out var struck);
            var way = velocity.normalized;
            transform.rotation = Quaternion.LookRotation(way);
            transform.position += float.IsPositiveInfinity(stop) ? travel : way * (stop + 5); // its point is in
            if (float.IsPositiveInfinity(stop)) return;
            landed = true;
            line = Slack;
            if (!struck)
            {
                left = Stuck;
                Fx.I.Dust(transform.position, -way, true);
                Sfx.At("Clank", transform.position);
                return;
            }
            left = Slack;
            transform.SetParent(struck.transform, true);
            Sfx.At("Chop", transform.position);
            struck.Damage(damage, way, Wound.Shot);
            Game.I.Weapons.sinceHit = 0;
            if (!struck.Alive) Game.I.Weapons.sinceKill = 0;
            else if (struck is Hunter hunter) hunter.Stagger(Movement.Flat(Game.I.Player.State.position - struck.Feet).normalized * Haul + Vector3.up * Lift);
        }

        /// Loose on the way out, tight once it's in something.
        void LateUpdate()
        {
            rope.enabled = line > 0 && !Game.I.Player.SeesSelf;
            Vector3 from = Weapons.Reel, to = transform.position - transform.forward * 12;
            for (var i = 0; i <= Bits; i++)
            {
                var t = i / (float)Bits;
                rope.SetPosition(i, Vector3.Lerp(from, to, t) + (landed ? Vector3.zero : Vector3.up * (Mathf.Sin(Mathf.PI * t) * (4 * Mathf.Sin(t * 11 + left * 40) - 14))));
            }
        }
    }
}
