using UnityEngine;

namespace PumpDump
{
    /// Your heart. You're a zombie, so it doesn't beat by itself: it holds a measure of blood that
    /// drains away, and you keep it going by pulling it out (Q) and squeezing it (fire). Run dry and
    /// you flatline: health drains until you beat it again.
    public class HeartRules
    {
        /// 1 full, 0 empty.
        public float blood = 1;
        /// The most it'll hold: less with a medic's clamp on it. And since that last changed.
        public float room = 1, sinceTended = 99;
        /// In your hand, so your weapons are put away, all but the revolver. And for how long.
        public bool held;
        public float heldFor;
        public float sinceSqueeze = 10, sincePulse = 10, sinceBeat = 10;
        /// Since a squeeze landed on the beat, and how many have in all.
        public float sincePerfect = 10;
        public int perfects;
        /// Since you gave it a squeeze without putting your gun away; and whether there was a hand free to do that beside it.
        public float sinceQuick = 99;
        public bool beside;
        /// How nearly you're facing the way on, 0..1, while it's held. It beats harder for it.
        public float pull = Unsure;
        public const float Unsure = 0.3f, QuickTime = 0.4f;
        /// Out for a moment, for one of those.
        public bool Quick => !held && sinceQuick < QuickTime;
        public int bpm = 30;
        /// Going far too fast. And since that began or ended.
        public bool hyper;
        public float sinceHyper = 99;

        public bool Flatlined => blood <= 0;

        public void Drain(float dt, float lasts) => blood = Mathf.Max(blood - dt / Mathf.Max(lasts, 0.01f), 0);

        public void Add(float amount) => blood = Mathf.Min(blood + amount, room);

        /// So many clamps on it, a quarter of it each, down to half.
        public void Clamp(int clamps)
        {
            var most = Mathf.Max(1 - 0.25f * clamps, 0.5f);
            if (most == room) return;
            (room, sinceTended) = (most, 0);
            Add(0);
        }

        /// Whether it's had time to fill since the last squeeze.
        public bool Ready(HeartTuning t) => sinceSqueeze >= t.squeezeGap;

        /// Somebody wants to squeeze it. A touch early still counts, once it's ready; any earlier doesn't, and spoils the
        /// next one's timing, or hammering at it would hit the beat by luck as often as not.
        public bool Try(HeartTuning t)
        {
            var fair = sinceSqueeze >= t.squeezeGap - Early;
            hasty |= !fair;
            return fair;
        }
        const float Early = 0.1f;
        public bool hasty;

        /// Whether a squeeze right now would be on the beat: just before one, or just after.
        public bool OnBeat(HeartTuning t)
        {
            var between = 60f / bpm;
            return !Flatlined && Mathf.Min(sinceBeat, Mathf.Abs(between - sinceBeat)) <= Mathf.Min(t.beatSlack, t.beatShare * between);
        }

        /// On the beat it does more. Returns whether it did any good (the heart wasn't already full).
        public bool Squeeze(float amount, HeartTuning t)
        {
            var was = blood;
            if (OnBeat(t) && !hasty)
            {
                amount *= t.onBeat;
                sincePerfect = 0;
                perfects++;
            }
            Add(amount);
            sinceSqueeze = 0;
            hasty = false;
            return blood > was;
        }

        /// How much of the heart rate's boosts you're getting.
        public float Power(float fullAbove) => Mathf.Clamp01(blood / Mathf.Max(fullAbove, 1e-3f));

        public static string Name(Perk perk) => perk switch { Perk.Bloodlust => "BLOODLUST", Perk.Pulse => "PULSE", Perk.SecondHeart => "SECOND HEART", _ => "" };

        public static string Describe(Perk perk, HeartTuning t) => perk switch
        {
            Perk.Bloodlust => $"Every kill heals you {t.bloodlustHeal:0}.",
            Perk.Pulse => $"Squeezing your heart when it needs it blasts everything close around you. Once every {t.pulseCooldown:0} s.",
            _ => $"The first time you die, you get back up with {t.secondHeartHealth * 100:0}% health.",
        };
    }

    /// The player's health.
    public class Health
    {
        /// Seconds without being hurt before it starts coming back, and how fast.
        public const float RegenDelay = 4, RegenRate = 10;

        public float current = 100, max = 100;
        public float sinceHurt, flash;

        /// Losing it without being hit (flatlining): no flash, but no healing while it goes on.
        public void Bleed(float amount)
        {
            current -= amount;
            sinceHurt = 0;
        }

        public void Hit(float damage)
        {
            Bleed(damage);
            flash = 1;
        }

        public void Heal(float amount) => current = Mathf.Min(current + amount, max);

        public void Tick(float dt)
        {
            sinceHurt += dt;
            if (sinceHurt > RegenDelay) Heal(RegenRate * dt);
        }

        public void Reset(float health, float maximum)
        {
            max = maximum;
            current = Mathf.Min(health, maximum);
            sinceHurt = 0;
        }
    }
}
