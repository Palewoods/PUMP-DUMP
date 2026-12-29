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
        public GunTuning revolver = new() { magazine = 6, interval = 0.3f, reloadTime = 1.4f, damage = 65, range = 9000 };
        public GunTuning shotgun = new() { magazine = 2, interval = 0.22f, reloadTime = 1.15f, pellets = 12, spread = 5.5f, damage = 12, range = 6000 };
        public GunTuning rifle = new() { magazine = 50, automatic = true, interval = 0.075f, reloadTime = 2, spread = 2.2f, damage = 12, range = 7000 };
        public LauncherTuning launcher = new() { interval = 0.2f, reloadTime = 1.1f, rocketSpeed = 2200, directDamage = 100, splashDamage = 90, splashRadius = 260, knockback = 1500 };
    }
}
