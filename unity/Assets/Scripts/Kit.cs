using System;
using System.Collections.Generic;
using UnityEngine;

namespace PumpDump
{
    /// Every asset the code needs by name, gathered by the editor's Build menu into one file.
    public class Kit : ScriptableObject
    {
        [Serializable]
        public class SheetAsset
        {
            public string name;
            public Texture2D texture;
            public TextAsset info;
        }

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
        public SheetAsset[] sheets;
        /// Weapons in the hands, as models: see Held.
        public HeldAsset[] held;
        public AudioClip[] sounds;
        public GameObject[] hunters;
        public GameObject zombie, dummy, gibs, rocket, bits;
        /// What stands about in the levels.
        public GameObject[] props;
        /// Surfaces and things on walls, named as their textures are.
        public Material[] pictures;
        public Material puff, burst, drop, explosion, spray, splat, hole, slug, glow, muzzle, tracer, pulse, beacon, shade, rope, sky;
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

        static readonly Dictionary<string, Sheet> opened = new();

        public Sheet Sheet(string name)
        {
            if (opened.TryGetValue(name, out var sheet)) return sheet;
            var asset = Array.Find(sheets, s => s.name == name);
            return opened[name] = new Sheet(asset.texture, JsonUtility.FromJson<Sheet.Info>(asset.info.text));
        }
    }

    /// Animation frames packed in one picture, and where on the 640 x 360 screen they go.
    public class Sheet
    {
        [Serializable]
        public class Info
        {
            public int width, height, x, y, columns, count;
            public Anim[] anims;
        }

        [Serializable]
        public class Anim
        {
            public string name;
            public int first, count;
        }

        public readonly Texture2D texture;
        public readonly Info info;

        public Sheet(Texture2D texture, Info info)
        {
            this.texture = texture;
            this.info = info;
        }

        /// The frame `t` (0..1) of the way through an animation.
        public Rect Frame(string anim, float t)
        {
            var a = Array.Find(info.anims, x => x.name == anim);
            var i = a.first + Mathf.Clamp((int)(t * a.count), 0, a.count - 1);
            float w = texture.width, h = texture.height;
            return new Rect(i % info.columns * info.width / w, 1 - (i / info.columns + 1) * info.height / h, info.width / w, info.height / h);
        }

        public int Count(string anim) => Array.Find(info.anims, x => x.name == anim).count;
    }

    /// One-off sounds.
    public static class Sfx
    {
        static readonly Dictionary<string, AudioClip> clips = new();
        static AudioSource[] flat, placed;
        static int nextFlat, nextPlaced;

        /// In your head.
        public static void Play(string name, float volume = 1, float vary = 0.05f)
        {
            Ready();
            Go(flat[nextFlat++ % flat.Length], name, volume, vary);
        }

        /// Out in the world.
        public static void At(string name, Vector3 at, float volume = 1, float vary = 0.08f)
        {
            Ready();
            var source = placed[nextPlaced++ % placed.Length];
            source.transform.position = at;
            Go(source, name, volume, vary);
        }

        static void Go(AudioSource source, string name, float volume, float vary)
        {
            source.clip = clips[name];
            source.volume = volume;
            source.pitch = UnityEngine.Random.Range(1 - vary, 1 + vary);
            source.Play();
        }

        static void Ready()
        {
            if (flat != null && flat[0]) return;
            clips.Clear();
            foreach (var clip in Kit.I.sounds) clips[clip.name] = clip;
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
            flat = new AudioSource[16];
            placed = new AudioSource[20];
            for (var i = 0; i < flat.Length; i++) flat[i] = Make(false);
            for (var i = 0; i < placed.Length; i++) placed[i] = Make(true);
        }
    }
}
