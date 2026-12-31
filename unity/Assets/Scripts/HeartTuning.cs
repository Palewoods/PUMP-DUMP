using System;
using UnityEngine;

namespace PumpDump
{
    public enum Perk { None, Bloodlust, Pulse, SecondHeart }

    [Serializable]
    public class Tier
    {
        public string name;
        public int bpm;
        [Tooltip("Seconds a full heart lasts")] public float lasts;
        public float damage = 1;
        [Tooltip("Weapon spread multiplier: lower is more accurate")] public float spread = 1;
        [Tooltip("Maximum health")] public float health = 100;
        public float speed = 1;
        [Tooltip("How much faster you shoot and slash")] public float attack = 1;
        [Tooltip("Reload time multiplier: lower is faster")] public float reload = 1;
        [Tooltip("Aim assist, degrees. Only shots within 10 units per degree of a target bend")] public float assist;
    }

    /// Edit Assets/Data/Heart in the inspector, even while playing.
    [CreateAssetMenu(menuName = "PUMP&DUMP/Heart tuning")]
    public class HeartTuning : ScriptableObject
    {
        [Tooltip("How much of the heart one squeeze refills")] public float squeeze = 0.15f;
        [Tooltip("Seconds before it can be squeezed again")] public float squeezeGap = 0.4f;
        [Tooltip("How many times as much a squeeze on the beat does")] public float onBeat = 2;
        [Tooltip("How near the beat that has to be, in seconds, and at most what share of the time between two")] public float beatSlack = 0.12f, beatShare = 0.2f;
        [Tooltip("The same as the first two, for a squeeze without putting your gun away")] public float quickSqueeze = 0.07f, quickGap = 1.5f;
        [Tooltip("Health lost per second while flatlining")] public float flatlineDamage = 10;
        public float warnBelow = 0.3f;
        [Tooltip("With less blood than this the boosts fade, to nothing on an empty heart")] public float fullPowerAbove = 0.5f;
        [Tooltip("Slowest first. The last one also gets a perk")] public Tier[] tiers =
        {
            new() { name = "DORMANT", bpm = 30, lasts = 40 },
            new() { name = "STEADY", bpm = 60, lasts = 25, damage = 1.15f, spread = 0.9f, health = 125, speed = 1.05f, reload = 0.9f, assist = 1.5f },
            new() { name = "QUICK", bpm = 90, lasts = 15, damage = 1.3f, spread = 0.8f, health = 150, speed = 1.1f, reload = 0.8f, assist = 2.5f },
            new() { name = "POUNDING", bpm = 130, lasts = 10, damage = 1.5f, spread = 0.7f, health = 175, speed = 1.15f, reload = 0.7f, assist = 3.5f },
            new() { name = "RACING", bpm = 180, lasts = 6, damage = 1.75f, spread = 0.6f, health = 200, speed = 1.2f, reload = 0.6f, assist = 4.5f },
        };

        [Header("Hyper: once a run, for as long as you can keep it pumped")]
        [Tooltip("Your health stays as it was")] public Tier hyper = new() { name = "HYPER", bpm = 300, lasts = 3.5f, damage = 1.75f, spread = 0.6f, health = 200, speed = 1.35f, attack = 2.5f, reload = 0.35f, assist = 4.5f };
        [Tooltip("How much worse everything hurts meanwhile")] public float hyperHurt = 2.5f;

        [Header("Second wind: once between checkpoints, a last chance to start it again")]
        [Tooltip("Seconds you get")] public float windTime = 2;
        [Tooltip("Squeezes it takes, and the least time between them")] public int windPumps = 5;
        public float windGap = 0.15f;
        [Tooltip("Health you get up with, and seconds nothing can hurt you after")] public float windHealth = 20, windSafe = 1.2f;

        [Header("Perks")]
        [Tooltip("Health back per kill")] public float bloodlustHeal = 20;
        public float pulseDamage = 20, pulseRadius = 220, pulseCooldown = 2;
        [Tooltip("Share of your health the first death leaves you with")] public float secondHeartHealth = 0.5f;
    }

    /// What the heart rate does for you right now.
    public struct Boosts
    {
        public float damage, spread, reload, speed, attack, assist;

        public static readonly Boosts None = new() { damage = 1, spread = 1, reload = 1, speed = 1, attack = 1 };

        /// A tier's boosts at `power` 0..1: every multiplier slides towards 1. Health never fades.
        public static Boosts Of(Tier t, float power) => new()
        {
            damage = Mathf.Lerp(1, t.damage, power),
            spread = Mathf.Lerp(1, t.spread, power),
            reload = Mathf.Lerp(1, t.reload, power),
            speed = Mathf.Lerp(1, t.speed, power),
            attack = Mathf.Lerp(1, t.attack, power),
            assist = t.assist * Mathf.Clamp01(power),
        };
    }
}
