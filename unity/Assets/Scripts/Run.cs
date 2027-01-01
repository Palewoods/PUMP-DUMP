using System;
using System.Collections.Generic;
using UnityEngine;

namespace PumpDump
{
    /// A run as it's kept between sessions: one at a time, written at every checkpoint and level.
    [Serializable]
    public class Run
    {
        /// Goes up when a level's laid out afresh, and where you'd got to in the old one is nowhere any more.
        const int Now = 2;
        public int version = Now;
        public int level, tier;
        public Perk perk;
        public bool woken, hyped;
        public Upgrades upgrades;
        public List<int> secretLevels = new();
        public List<Vector3> secrets = new();
        /// Whether it had got to a checkpoint in that level, and which. (An empty one comes back as something, not nothing.)
        public bool stopped;
        public Game.Stop stop;

        const string Key = "Run";
        static string text;
        static Run read;

        /// A scripted run (see Dev) neither has the player's nor changes it.
        static string Text => text ??= Dev.Running ? "" : PlayerPrefs.GetString(Key);

        public static void Keep(Run run) => Write(JsonUtility.ToJson(run));
        public static void Drop() => Write("");

        static void Write(string to)
        {
            (text, read) = (to, null);
            if (Dev.Running) return;
            PlayerPrefs.SetString(Key, to);
            PlayerPrefs.Save();
        }

        /// Null if there's none, or it makes no sense.
        public static Run Read()
        {
            if (Text == "") return null;
            Run run;
            try { run = JsonUtility.FromJson<Run>(Text); }
            catch (ArgumentException) { run = null; }
            if (run != null && (run.version != Now || !Text.Contains("\"version\""))) run.stopped = false;
            var good = run != null && run.level > Levels.Training && run.level < Levels.All.Length && run.tier >= 0 && run.tier < Kit.I.heart.tiers.Length && run.upgrades is { Whole: true }
                && run.secrets.Count == run.secretLevels.Count && run.secretLevels.TrueForAll(l => l >= 0 && l < Levels.All.Length)
                && (!run.stopped || (run.stop?.weapons is { owned: { Length: 5 }, loaded: not null, spare: not null } had && had.loaded.Length == had.spare.Length && had.current is >= WeaponKind.Knife and <= WeaponKind.Launcher
                    && run.stop.dead.TrueForAll(i => i >= 0 && i < Levels.All[run.level].hunters.Length)));
            if (!good) Drop();
            return good ? run : null;
        }

        /// The one that's kept, to look at but not to play from. Null if there's none.
        public static Run Kept => Text == "" ? null : read ??= Read();
    }
}
