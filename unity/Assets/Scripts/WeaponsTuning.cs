using System;
using UnityEngine;

namespace PumpDump
{
    public enum WeaponKind { Knife, Revolver, Shotgun, Rifle, Launcher }

    [Serializable]
    public class MeleeTuning
    {
        public float damage, reach;
        [Tooltip("How wide the slash sweeps, degrees")] public float arc;
        public float interval;
        [Tooltip("Seconds a swing takes, and how far into it the blow lands")] public float swing = 0.28f, lands;
        [Tooltip("How hard it knocks people back, units/s")] public float shove;

        public MeleeTuning Copy() => (MeleeTuning)MemberwiseClone();
    }

    [Serializable]
    public class GunTuning
    {
        public int magazine = 1;
        [Tooltip("Fires for as long as the trigger is held")] public bool automatic;
        public float interval, reloadTime;
        [Tooltip("Pellets per shot, evenly filling a cone of this half-angle (degrees)")] public int pellets = 1;
        public float spread;
        [Tooltip("Per pellet")] public float damage;
        public float range;

        public GunTuning Copy() => (GunTuning)MemberwiseClone();
    }

    [Serializable]
    public class LauncherTuning
    {
        public int magazine = 1;
        public float interval, reloadTime, rocketSpeed, directDamage, splashDamage, splashRadius;
        [Tooltip("How hard the blast shoves you, units/s")] public float knockback;

        public LauncherTuning Copy() => (LauncherTuning)MemberwiseClone();
    }

    /// Edit Assets/Data/Weapons in the inspector, even while playing. Hunters and the staff with knives have 120 health.
    [CreateAssetMenu(menuName = "PUMP&DUMP/Weapons tuning")]
    public class WeaponsTuning : ScriptableObject
    {
        public MeleeTuning knife = new() { damage = 35, reach = 130, arc = 80, interval = 0.42f };
        /// Stands in for the knife: a heavy swing with it, and what each tenth of a second does while it's running.
        public MeleeTuning complaint = new() { damage = 65, reach = 185, arc = 100, interval = 0.95f, swing = 0.62f, lands = 0.24f, shove = 160 };
        public MeleeTuning chain = new() { damage = 12, reach = 150, arc = 46, interval = 0.1f };
        public GunTuning revolver = new() { magazine = 6, interval = 0.3f, reloadTime = 1.4f, damage = 65, range = 9000 };
        /// Stands in for the revolver: the same damage over a second, but in nails, and only close up.
        public GunTuning nailGun = new() { magazine = 30, automatic = true, interval = 0.12f, reloadTime = 1.6f, spread = 1.6f, damage = 26, range = 2200 };
        /// So does this: weaker, but quicker, and thirteen before it's empty.
        public GunTuning homobonus = new() { magazine = 13, interval = 0.16f, reloadTime = 1.25f, damage = 35, range = 9000 };
        public GunTuning shotgun = new() { magazine = 2, interval = 0.22f, reloadTime = 1.15f, pellets = 12, spread = 4.2f, damage = 12, range = 6000 };
        /// Stands in for the shotgun: one shot, but it goes a long way and leaves them burning.
        public GunTuning flareGun = new() { magazine = 1, interval = 0.2f, reloadTime = 0.95f, damage = 60, range = 9000 };
        /// So does this: one shot again, but whoever lives through it is hauled over to you.
        public GunTuning harpoon = new() { magazine = 1, interval = 0.2f, reloadTime = 1.25f, damage = 95, range = 7000 };
        public GunTuning rifle = new() { magazine = 50, automatic = true, interval = 0.075f, reloadTime = 2, spread = 1.3f, damage = 14, range = 7000 };
        public LauncherTuning launcher = new() { interval = 0.2f, reloadTime = 1.1f, rocketSpeed = 2200, directDamage = 100, splashDamage = 90, splashRadius = 260, knockback = 1500 };
    }
}
