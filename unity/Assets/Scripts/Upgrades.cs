using System.Collections.Generic;
using UnityEngine;

namespace PumpDump
{
    /// Clear a level and you pick one: the next level (of two) of a weapon or of your perk. They last
    /// for the run and start again from the title screen.
    [System.Serializable]
    public class Upgrades
    {
        public const int MaxLevel = 2;
        public const float BloodletterHeal = 10, BloodletterBlood = 0.08f, RicochetRange = 1200, BoomstickShove = 650, QuadDamage = 0.55f;
        public const int Pierce = 3;
        /// Homing rockets: how far off their heading they look (degrees), and how fast they turn (radians/s).
        public const float HomingCone = 70, HomingTurn = 4;
        public const float FrenzyBlood = 0.2f;

        [SerializeField] int[] weapons = new int[5];
        [SerializeField] Perk perk;
        [SerializeField] int perkLevel;

        /// Not something half read from a save.
        public bool Whole => weapons is { Length: 5 };
        public int Level(WeaponKind kind) => weapons[(int)kind];
        public bool Has(WeaponKind kind, int level) => Level(kind) >= level;
        public int Level(Perk p) => p != Perk.None && p == perk ? perkLevel : 0;

        /// One thing to upgrade: a weapon, or (perk set) a perk.
        public struct Offer
        {
            public WeaponKind weapon;
            public Perk perk;
            public string thing, name, what;
            public int level;
        }

        /// What's on offer before a level: no use improving a gun you haven't got yet.
        public List<Offer> Offers(Perk current, int next)
        {
            var offers = new List<Offer>();
            for (var kind = WeaponKind.Knife; kind <= WeaponKind.Launcher; kind++)
                if (Levels.Carried(kind, next) && Level(kind) < MaxLevel)
                {
                    var (name, what) = Describe(kind, Level(kind) + 1);
                    offers.Add(new Offer { weapon = kind, thing = Weapons.Name(kind), name = name, what = what, level = Level(kind) + 1 });
                }
            if (current != Perk.None && Level(current) < MaxLevel)
            {
                var (name, what) = Describe(current, Level(current) + 1);
                offers.Add(new Offer { perk = current, thing = HeartRules.Name(current), name = name, what = what, level = Level(current) + 1 });
            }
            return offers;
        }

        public void Take(Offer offer)
        {
            if (offer.perk == Perk.None) weapons[(int)offer.weapon] = Mathf.Min(weapons[(int)offer.weapon] + 1, MaxLevel);
            else
            {
                perkLevel = Mathf.Min(Level(offer.perk) + 1, MaxLevel);
                perk = offer.perk;
            }
        }

        /// `running`: a tooth of the saw, rather than a swing of whatever it is.
        public MeleeTuning Knife(WeaponsTuning t, bool running = false)
        {
            var knife = Odd.Used(WeaponKind.Knife) == null ? t.knife : running ? t.chain : t.complaint;
            if (!Has(WeaponKind.Knife, 1)) return knife;
            knife = knife.Copy();
            knife.damage *= 1.6f;
            knife.reach += 40;
            knife.arc += 30;
            return knife;
        }

        /// A bullet gun's numbers with this run's upgrades. Null for the knife and the launcher.
        public GunTuning Gun(WeaponsTuning t, WeaponKind kind)
        {
            var gun = kind switch { WeaponKind.Revolver => Odd.Used(kind) switch { "NailGun" => t.nailGun, "Homobonus" => t.homobonus, _ => t.revolver }, WeaponKind.Shotgun => Odd.Used(kind) switch { "FlareGun" => t.flareGun, "Harpoon" => t.harpoon, _ => t.shotgun }, WeaponKind.Rifle => t.rifle, _ => null };
            if (gun == null || Level(kind) == 0) return gun;
            gun = gun.Copy();
            if (kind == WeaponKind.Revolver)
            {
                gun.automatic = true;
                gun.interval *= 0.55f;
            }
            else if (Odd.Used(kind) == "Harpoon") gun.damage *= 1.5f;
            else if (Odd.Used(kind) == null) gun.magazine *= 2;
            if (Has(kind, 2)) gun.damage *= kind switch { WeaponKind.Shotgun => 1.25f, WeaponKind.Rifle => 1.2f, _ => 1 };
            return gun;
        }

        public float BloodlustHeal(HeartTuning t) => t.bloodlustHeal * (Level(Perk.Bloodlust) >= 1 ? 1.75f : 1);
        public float PulseRadius(HeartTuning t) => t.pulseRadius * (Level(Perk.Pulse) >= 1 ? 1.5f : 1);
        public float PulseDamage(HeartTuning t) => t.pulseDamage * (Level(Perk.Pulse) >= 1 ? 1.75f : 1);
        public float PulseCooldown(HeartTuning t) => t.pulseCooldown * (Level(Perk.Pulse) >= 2 ? 0.45f : 1);
        public float ReviveHealth(HeartTuning t) => Level(Perk.SecondHeart) >= 1 ? 1 : t.secondHeartHealth;
        public int Revives => Level(Perk.SecondHeart) >= 2 ? 2 : 1;

        public static (string name, string what) Describe(WeaponKind kind, int level) => (kind, level) switch
        {
            (WeaponKind.Knife, 1) when Odd.Used(kind) != null => ("OFF THE LEAD", "Hits much harder and reaches further, in a wider arc."),
            (WeaponKind.Revolver, 1) when Odd.Used(kind) == "NailGun" => ("HIGH PRESSURE", "Drives its nails nearly twice as fast."),
            (WeaponKind.Revolver, _) when Odd.Used(kind) == "NailGun" => ("RICOCHET", "A nail that hits someone bounces on to the next one nearby."),
            (WeaponKind.Revolver, 1) when Odd.Used(kind) == "Homobonus" => ("TIME IS MONEY", "Hold the trigger to empty it, nearly twice as fast."),
            (WeaponKind.Shotgun, 1) when Odd.Used(kind) == "Harpoon" => ("WHALING IRON", "A heavier head: it hits half as hard again."),
            (WeaponKind.Shotgun, 1) when Odd.Used(kind) == "FlareGun" => ("MAGNESIUM", "They burn for longer, and it catches: whoever's standing near them goes up too."),
            (WeaponKind.Knife, 1) => ("THE GOOD KNIFE", "For board meetings. Hits much harder and reaches further, in a wider arc."),
            (WeaponKind.Knife, _) => ("BLOODLETTER", "Every hit heals you and puts a little blood back in your heart."),
            (WeaponKind.Revolver, 1) => ("DOUBLE ACTION", "Hold the trigger to empty it, nearly twice as fast."),
            (WeaponKind.Revolver, _) => ("RICOCHET", "A bullet that hits someone bounces on to the next one nearby."),
            (WeaponKind.Shotgun, 1) => ("LIBERATOR", "Four short barrels in a square: four shots before a reload."),
            (WeaponKind.Shotgun, _) => ("BOOMSTICK", "Harder-hitting shells, and every shot throws you backwards. Shoot the floor to fly."),
            (WeaponKind.Rifle, 1) => ("TAPED MAGAZINES", "Two magazines taped together: 100 rounds."),
            (WeaponKind.Rifle, _) => ("PIERCING ROUNDS", "Harder-hitting bullets that go straight through people."),
            (_, 1) => ("M202", "A box with four barrels: one squeeze fires all four rockets."),
            _ => ("HOMING ROCKETS", "Rockets lock on to whoever's in front of them and chase them down."),
        };

        public static (string name, string what) Describe(Perk perk, int level) => (perk, level) switch
        {
            (Perk.Bloodlust, 1) => ("FEAST", "Kills heal you nearly twice as much."),
            (Perk.Bloodlust, _) => ("FRENZY", "Kills also put blood back in your heart."),
            (Perk.Pulse, 1) => ("SHOCKWAVE", "Pulses reach half as far again, and hit much harder."),
            (Perk.Pulse, _) => ("QUICKENING", "Pulse more than twice as often."),
            (_, 1) => ("STRONG HEART", "Your second heart brings you back at full health."),
            _ => ("THIRD HEART", "Come back twice in each level, not once."),
        };
    }
}
