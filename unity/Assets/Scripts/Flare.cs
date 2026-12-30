using UnityEngine;

namespace PumpDump
{
    /// What the flare gun fires: it drops a little as it goes, sets light to whoever it hits, and burns out where it lands.
    public class Flare : MonoBehaviour
    {
        const float Speed = 3400, Fall = 420, Life = 4, Lying = 2.5f;
        static readonly Color Red = new(1, 0.28f, 0.16f);

        Vector3 velocity;
        float damage, left = Life;
        /// How long what it hits burns, and whether that spreads.
        float burn;
        bool catches, landed;

        public static void Launch(Vector3 from, Vector3 way, float damage, float burn, bool catches)
        {
            var flare = new GameObject("Flare").AddComponent<Flare>();
            flare.transform.position = from;
            (flare.velocity, flare.damage, flare.burn, flare.catches) = (way * Speed, damage, burn, catches);
            Glow(flare.transform, Red, 700, 2.4f);
        }

        public static void Glow(Transform on, Color colour, float range, float power)
        {
            var light = new GameObject("Glow").AddComponent<Light>();
            light.transform.SetParent(on, false);
            (light.color, light.range, light.intensity) = (colour, range, Fx.Bright(power));
        }

        void FixedUpdate()
        {
            var dt = Time.fixedDeltaTime;
            left -= dt;
            if (left <= 0)
            {
                Destroy(gameObject);
                return;
            }
            var from = transform.position;
            Fx.I.Fire(from, landed ? 26 : 20, 0.22f);
            if (landed)
            {
                if (Random.value < 0.3f) Fx.I.Smoke(from, 16);
                return;
            }
            velocity += Vector3.down * (Fall * dt);
            if (Portal.Carry(ref from, ref velocity, dt))
            {
                transform.position = from;
                return;
            }
            var travel = velocity * dt;
            var stop = Target.Meet(from, travel, out var struck);
            Fx.I.Smoke(from, 9);
            if (float.IsPositiveInfinity(stop))
            {
                transform.position += travel;
                return;
            }
            var way = velocity.normalized;
            transform.position = from + way * Mathf.Max(stop - 3, 0);
            landed = true;
            Sfx.At("Fizz", transform.position);
            if (!struck)
            {
                left = Lying;
                return;
            }
            struck.Damage(damage, way, Wound.Shot);
            Burning.Light(struck, burn, catches);
            Destroy(gameObject);
        }
    }

    /// Somebody's on fire. It gets round a shield.
    public class Burning : MonoBehaviour
    {
        const float Tick = 0.25f, Damage = 26, Reach = 90, Embers = 1.5f;

        Target target;
        float left, until = Tick;
        bool catches;

        public static void Light(Target target, float seconds, bool catches)
        {
            if (target is Armoured) return;
            if (!target.TryGetComponent<Burning>(out var fire))
            {
                fire = target.gameObject.AddComponent<Burning>();
                fire.target = target;
                Flare.Glow(fire.transform, new Color(1, 0.5f, 0.2f), 360, 1.2f);
                fire.transform.Find("Glow").localPosition = Vector3.up * 50;
            }
            fire.left = Mathf.Max(fire.left, seconds);
            fire.catches |= catches;
        }

        void FixedUpdate()
        {
            var dt = Time.fixedDeltaTime;
            left -= dt;
            if (!target.Alive) left = Mathf.Min(left, Embers);
            if (left <= 0)
            {
                Destroy(transform.Find("Glow").gameObject);
                Destroy(this);
                return;
            }
            var half = target.Alive ? target.half * 0.8f : new Vector3(24, 4, 24);
            var at = target.Feet + new Vector3(Random.Range(-half.x, half.x), Random.Range(0, half.y * 2), Random.Range(-half.z, half.z));
            Fx.I.Fire(at, Random.Range(26, 46), Random.Range(0.3f, 0.5f));
            if (Random.value < 0.08f) Fx.I.Smoke(at + Vector3.up * 30, 22);
            until -= dt;
            if (until > 0 || !target.Alive) return;
            until += Tick;
            target.Damage(Damage * Tick, Vector3.zero, Wound.Burn);
            if (!catches) return;
            foreach (var other in Target.All)
                if (other != target && other.Alive && !other.GetComponent<Burning>() && Vector3.Distance(other.Middle, target.Middle) < Reach) Light(other, 3, false);
        }
    }
}
