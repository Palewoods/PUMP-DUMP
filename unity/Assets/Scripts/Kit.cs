using System;
using System.Collections.Generic;
using UnityEngine;

namespace PumpDump
{
    /// Every asset the code needs by name, gathered by the editor's Build menu into one file.
    public class Kit : ScriptableObject
    {
        [Serializable]
        public class HeldAsset
        {
            public string name;
            public GameObject model;
            public TextAsset poses;
        }

        public MovementTuning movement;
        public WeaponsTuning weapons;
        public HeartTuning heart;
        /// Weapons in the hands, as models: see Held.
        public HeldAsset[] held;
        public AudioClip[] sounds, music;
        public GameObject morrow;
        /// Head of security, on the top floor.
        public GameObject thrasher;
        public GameObject[] hunters;
        public GameObject zombie, dummy, gibs, rocket, bits;
        /// What stands about in the levels.
        public GameObject[] props;
        /// Surfaces and things on walls, named as their textures are.
        public Material[] pictures;
        public Material puff, burst, drop, explosion, flame, spray, splat, hole, slug, glow, muzzle, tracer, pulse, beacon, seen, shade, tuft, sky, sea, rain, bolt;
        /// White, whatever the light and the fog are doing.
        public Material paper;
        /// What hangs in a doorway that leads somewhere else: see Portal.
        public Material portal;
        /// Nothing at all comes back from it.
        public Material black;
        /// The HUD's and menus' pieces.
        public Texture2D[] art;
        public TextAsset fonts;
        public UnityEngine.Rendering.VolumeProfile look;

        static Kit loaded;
        public static Kit I => loaded ? loaded : loaded = Resources.Load<Kit>("Kit");

        public GameObject Prop(string name) => Find(props, name);
        public Material Picture(string name) => Find(pictures, name);

        static T Find<T>(T[] all, string name) where T : UnityEngine.Object =>
            Array.Find(all, x => x.name == name) is { } found && found ? found : throw new ArgumentException($"The kit has no {name}: run PUMP&DUMP > Build kit");
    }

    /// One-off sounds.
    public static class Sfx
    {
        /// Every take of each sound: Splat1, Splat2 and so on are all Splat.
        static readonly Dictionary<string, List<AudioClip>> clips = new();
        static AudioSource[] flat, placed;
        static int nextFlat, nextPlaced;

        /// In your head.
        public static void Play(string name, float volume = 1, float vary = 0.05f, float wait = 0)
        {
            Ready();
            Go(flat[nextFlat++ % flat.Length], name, volume, vary, wait);
        }

        /// How long the first take of it is.
        public static float Long(string name)
        {
            Ready();
            return clips[name][0].length;
        }

        /// Out in the world.
        public static void At(string name, Vector3 at, float volume = 1, float vary = 0.08f)
        {
            Ready();
            var source = placed[nextPlaced++ % placed.Length];
            source.transform.position = at;
            Go(source, name, volume, vary);
        }

        static void Go(AudioSource source, string name, float volume, float vary, float wait = 0)
        {
            // Never the same take twice running: the last one goes to the back.
            var takes = clips[name];
            var i = UnityEngine.Random.Range(0, Mathf.Max(1, takes.Count - 1));
            source.clip = takes[i];
            takes.RemoveAt(i);
            takes.Add(source.clip);
            source.volume = volume * Settings.Loudness(name);
            source.pitch = UnityEngine.Random.Range(1 - vary, 1 + vary);
            source.PlayDelayed(wait);
        }

        static void Ready()
        {
            if (flat != null && flat[0]) return;
            clips.Clear();
            foreach (var clip in Kit.I.sounds)
            {
                var name = clip.name.TrimEnd('1', '2', '3', '4');
                if (!clips.TryGetValue(name, out var takes)) clips[name] = takes = new();
                takes.Add(clip);
            }
            var root = new GameObject("Sounds");
            UnityEngine.Object.DontDestroyOnLoad(root);
            AudioSource Make(bool spatial)
            {
                var go = new GameObject("Source");
                go.transform.SetParent(root.transform);
                var s = go.AddComponent<AudioSource>();
                s.playOnAwake = false;
                s.spatialBlend = spatial ? 0.85f : 0;
                s.rolloffMode = AudioRolloffMode.Linear;
                s.minDistance = 250;
                s.maxDistance = 5500;
                s.dopplerLevel = 0;
                return s;
            }
            flat = new AudioSource[24];
            placed = new AudioSource[28];
            for (var i = 0; i < flat.Length; i++) flat[i] = Make(false);
            for (var i = 0; i < placed.Length; i++) placed[i] = Make(true);
        }
    }
}
