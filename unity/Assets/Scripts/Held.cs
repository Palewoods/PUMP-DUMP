using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace PumpDump
{
    /// The weapon or heart in your hands: a real model, on a camera of its own so it never pokes through walls and doesn't
    /// stretch when the view widens. Where it sits and how it reloads is worked out in blender/firstperson.py.
    public class Held : MonoBehaviour
    {
        public const int Layer = 8;
        /// The rendering layer only what's held is on. It needs its name in the project's tags and layers, or its light is ignored.
        const uint LitBy = 1 << 1;
        /// Degrees up and down, as in firstperson.py.
        const float Lens = 58;
        const float FlashTime = 0.06f, SqueezeTime = 0.3f;

        [Serializable]
        class Poses
        {
            /// Position, then turn (x y z w).
            public float[] idle, muzzle, kick;
            /// Which way the club's eyes can slide.
            public float[] across;
            public float scale, flash;
            public string[] hidden;
            public Pose[] reload, swing;
            public Blow[] hits;
        }

        /// Something striking home during a reload: how far through, how hard it knocks the view (up is positive), and its
        /// sound. `empty`: the spent cases fly out.
        [Serializable]
        public class Blow
        {
            public float at, knock;
            public string sound;
            public bool empty;
        }

        [Serializable]
        class Pose
        {
            public float[] whole;
            public Piece[] pieces;
        }

        [Serializable]
        class Piece
        {
            public string name;
            public float[] at;
            public bool gone;
        }

        class Weapon
        {
            public Transform root;
            public Poses poses;
            /// The moving parts and where they rest.
            public readonly Dictionary<string, (Transform part, Vector3 at, Quaternion turn)> parts = new();
            public SkinnedMeshRenderer[] soft;
            public Material[] paint;
        }

        /// How much further out than in firstperson.py each rests, unless you hold them in the centre. The heart is in your
        /// other hand.
        static readonly (string name, Vector3 by)[] Out =
        {
            ("Shotgun", new Vector3(2.4f, -0.3f, 0)), ("Revolver", new Vector3(3, -0.4f, 0.6f)), ("Homobonus", new Vector3(3, -0.4f, 0.6f)), ("Knife", new Vector3(1, 0, 0)), ("Launcher", new Vector3(0.8f, 0, 0)), ("Hound", new Vector3(1.2f, 0, 0)), ("Harpoon", new Vector3(2.4f, -0.3f, 0)), ("NailGun", new Vector3(2.6f, -0.3f, 0)), ("FlareGun", new Vector3(2.8f, -0.4f, 0.4f)), ("Heart", new Vector3(-4.8f, -0.2f, 5)),
        };

        static readonly Dictionary<string, Poses> read = new();
        readonly Dictionary<string, Weapon> weapons = new();
        /// Turned inside out, as in a mirror, when you're left-handed.
        Transform hands;
        Transform flash;
        Light lamp;
        Material fire;
        float swayed, lastYaw, lastPitch, falling;
        /// It has weight: where it's got to and how it's turned (pitch, yaw, roll), and how fast each is changing.
        Vector3 drift, drifting, lean, leaning;

        /// How far down the heart is when it's beside the revolver: 1 out of sight.
        float lowered = 1;

        /// The heart in your hand on the title screen, a picture of its own.
        public static RenderTexture Portrait { get; private set; }
        const float PortraitBeat = 1.5f, PortraitSqueeze = 4.5f;
        Camera portrait;
        readonly HeartRules onShow = new() { bpm = 40 };

        static Poses Read(string name)
        {
            if (!read.TryGetValue(name, out var poses)) poses = read[name] = JsonUtility.FromJson<Poses>(Array.Find(Kit.I.held, h => h.name == name).poses.text);
            return poses;
        }

        /// In the order they land.
        public static Blow[] Blows(string name) => Read(name).hits;

        public static void Create(Camera world)
        {
            world.cullingMask &= ~(1 << Layer);
            var held = new GameObject("Held").AddComponent<Held>();
            held.transform.SetParent(world.transform, false);
            held.hands = new GameObject("Hands").transform;
            held.hands.SetParent(held.transform, false);
            var camera = held.gameObject.AddComponent<Camera>();
            camera.fieldOfView = Lens;
            camera.nearClipPlane = 0.5f;
            camera.farClipPlane = 200;
            camera.cullingMask = 1 << Layer;
            var extra = camera.GetUniversalAdditionalCameraData();
            extra.renderType = CameraRenderType.Overlay;
            // The grading goes over both at once, so only the last camera asks for it.
            var below = world.GetUniversalAdditionalCameraData();
            extra.renderPostProcessing = true;
            below.renderPostProcessing = false;
            below.cameraStack.Add(camera);

            // A plain light of its own, or steel takes on the colour of the sky and looks like wood.
            var lamp = new GameObject("Lamp").AddComponent<Light>();
            lamp.transform.SetParent(held.transform, false);
            lamp.transform.localRotation = Quaternion.LookRotation(new Vector3(0.55f, -0.75f, 0.6f));
            lamp.type = LightType.Directional;
            held.lamp = lamp;
            lamp.intensity = 1.1f;
            lamp.GetUniversalAdditionalLightData().renderingLayers = LitBy;

            // As many pixels as it covers of the 640 x 360 screen, on nothing.
            Portrait = new RenderTexture(310, 229, 24, RenderTextureFormat.ARGB32) { filterMode = FilterMode.Point };
            held.portrait = new GameObject("Portrait").AddComponent<Camera>();
            held.portrait.transform.SetParent(held.transform, false);
            held.portrait.fieldOfView = 38;
            held.portrait.nearClipPlane = 0.5f;
            held.portrait.farClipPlane = 200;
            held.portrait.cullingMask = 1 << Layer;
            held.portrait.clearFlags = CameraClearFlags.SolidColor;
            held.portrait.backgroundColor = Color.clear;
            held.portrait.allowHDR = false;
            held.portrait.targetTexture = Portrait;

            var quad = GameObject.CreatePrimitive(PrimitiveType.Quad);
            Destroy(quad.GetComponent<Collider>());
            quad.name = "Flash";
            quad.layer = Layer;
            held.flash = quad.transform;
            held.flash.SetParent(held.hands, false);
            var look = quad.GetComponent<Renderer>();
            look.material = Kit.I.muzzle;
            held.fire = look.material;
            look.shadowCastingMode = ShadowCastingMode.Off;
        }

        Weapon Get(string name)
        {
            if (weapons.TryGetValue(name, out var weapon)) return weapon;
            var asset = Array.Find(Kit.I.held, h => h.name == name);
            weapon = weapons[name] = new Weapon { root = new GameObject(name).transform, poses = Read(name) };
            weapon.root.SetParent(hands, false);
            weapon.root.localScale = Vector3.one * weapon.poses.scale;
            // A model in one piece is that piece, turned as it came in, so it needs a holder of its own.
            foreach (var look in Instantiate(asset.model, weapon.root).GetComponentsInChildren<Renderer>())
            {
                var part = look.transform;
                part.gameObject.layer = Layer;
                look.shadowCastingMode = ShadowCastingMode.Off;
                look.renderingLayerMask |= LitBy;
                if (name == "Hound" && !part.name.StartsWith("Frame")) Boil(look);
                part.SetParent(weapon.root, true);
                weapon.parts[part.name.Replace("(Clone)", "")] = (part, part.localPosition, part.localRotation);
            }
            weapon.soft = weapon.root.GetComponentsInChildren<SkinnedMeshRenderer>();
            weapon.paint = Array.ConvertAll(weapon.root.GetComponentsInChildren<Renderer>(true), r => r.material);
            return weapon;
        }

        static Vector3 At(float[] p) => new(p[0], p[1], p[2]);
        static Quaternion Turn(float[] p) => new(p[3], p[4], p[5], p[6]);

        void LateUpdate()
        {
            var game = Game.I;
            var state = game.Weapons;
            // A slash takes over from whatever's out, and the heart from everything but the revolver.
            var swinging = state.Swinging;
            var alone = game.Heart.held && !game.Both;
            var name = alone ? "Heart" : Weapons.Model(swinging ? WeaponKind.Knife : state.current, game.Upgrades);
            var shown = game.Playing && (game.Ritual ? game.Heart.held : !game.Player.SeesSelf && !game.Unarmed);
            // The hand it's in is wanted for reloading.
            lowered = alone ? 0 : !Weapons.OneHanded(state.current) ? 1 : Mathf.MoveTowards(lowered, game.Both && !state.Loading ? 0 : 1, Time.deltaTime * 5);
            var beside = shown && !alone && lowered < 1;
            foreach (var (other, w) in weapons) w.root.gameObject.SetActive(shown && (other == name || (beside && other == "Heart")));
            flash.gameObject.SetActive(false);
            var mirrored = shown && Settings.Side == Side.Left;
            hands.localScale = new Vector3(mirrored ? -1 : 1, 1, 1);
            portrait.enabled = game.Menu.Current == Menu.Screen.Title;
            if (portrait.enabled) Exhibit();
            if (!shown) return;
            var mood = game.Tower ? game.Tower.Now.plan.mood : game.Level.mood;
            lamp.color = mood.hands;
            var weapon = Get(name);
            weapon.root.gameObject.SetActive(true);
            var poses = weapon.poses;
            // Steel only mirrors, so under an orange sky it would turn to rust: take some of the sun's colour back out.
            var sun = mood.sun;
            var grey = (sun.r + sun.g + sun.b) / 3;
            var tint = grey == 0 ? Color.white : Color.LerpUnclamped(Color.white, new Color(grey / sun.r, grey / sun.g, grey / sun.b), 0.2f);
            void Dress(Weapon what)
            {
                foreach (var paint in what.paint) paint.SetColor("_BaseColor", tint);
                foreach (var soft in what.soft) soft.renderingLayerMask = 1 | LitBy;
            }
            Dress(weapon);

            var centred = Settings.Side == Side.Centre;
            static Vector3 Aside(string what) => Array.Find(Out, o => what.StartsWith(o.name)).by;
            var aside = centred ? Vector3.zero : Aside(name);
            Vector3 at = At(poses.idle), idle = at + aside;
            var turn = Turn(poses.idle);
            if (alone) Beat(weapon, game.Heart, tint, ref at, ref turn);
            else if (swinging || (state.Gun.Reloading && poses.reload.Length > 0))
            {
                var frames = swinging ? poses.swing : poses.reload;
                var t = Mathf.Clamp01(swinging ? state.sinceSwing / state.SwingTime : state.Gun.reloading / state.Rules(state.current).reload) * (frames.Length - 1);
                Pose a = frames[(int)t], b = frames[Mathf.Min((int)t + 1, frames.Length - 1)];
                var f = t - (int)t;
                at = Vector3.Lerp(At(a.whole), At(b.whole), f);
                // Brought in to where the other hand can reach.
                aside *= 1 - 0.6f * Mathf.Sin(Mathf.PI * t / (frames.Length - 1));
                turn = Quaternion.Slerp(Turn(a.whole), Turn(b.whole), f);
                for (var i = 0; i < a.pieces.Length; i++)
                    Put(weapon, a.pieces[i].name, Vector3.Lerp(At(a.pieces[i].at), At(b.pieces[i].at), f), Quaternion.Slerp(Turn(a.pieces[i].at), Turn(b.pieces[i].at), f), a.pieces[i].gone);
            }
            else
                foreach (var part in weapon.parts.Keys) Put(weapon, part, Vector3.zero, Quaternion.identity, Array.IndexOf(poses.hidden, part) >= 0 || (part is "Rocket" or "Line" && state.Gun.loaded == 0));
            if (name == "Hound") Haunt(weapon, state);
            if (name == "Homobonus") Slide(weapon, state);

            at += aside;
            if (alone && !centred) Reach(game.Heart, ref at, ref turn);

            // Slammed back in an instant, flung a little past where it was, and shivering still.
            var fresh = !alone && !swinging && state.sinceShot < state.drawnFor;
            var k = fresh ? Spring(state.sinceShot, 9, 15) : 0;
            var side = state.Gun.loaded % 2 == 0 ? 1 : -1;
            var kick = Quaternion.Euler(-poses.kick[0] * k, side * poses.kick[0] * 0.12f * k, side * poses.kick[0] * 0.3f * k);
            var pivot = idle + Vector3.back * 6;
            at = pivot + kick * (at - pivot) + new Vector3(centred ? 0 : 0.35f * poses.kick[2], poses.kick[1], -poses.kick[2]) * k;
            turn = kick * turn;

            var swung = Vector3.zero;
            var tipped = Quaternion.identity;
            Sway(game, mirrored ? -1 : 1, (centred ? 1 : 1.5f) * Settings.Sway.Value, ref swung, ref tipped);
            (at, turn) = (at + swung, tipped * turn);
            if (beside)
            {
                var heart = Get("Heart");
                heart.root.gameObject.SetActive(true);
                Dress(heart);
                var where = At(heart.poses.idle);
                var way = Turn(heart.poses.idle);
                Beat(heart, game.Heart, tint, ref where, ref way);
                where += Aside("Heart");
                Reach(game.Heart, ref where, ref way);
                var down = Mathf.SmoothStep(0, 1, lowered);
                heart.root.localPosition = where + swung + new Vector3(-2, -13, -2) * down;
                heart.root.localRotation = Quaternion.Euler(38 * down, 0, 24 * down) * tipped * way;
            }
            if (centred && !alone) at += new Vector3(-idle.x, -0.6f, 0);
            // Snatched up from below when it's brought out, or put back in your hands after a slash.
            var up = swinging ? 0 : Spring(Mathf.Min(state.drawnFor, state.sinceSwing - state.SwingTime), 12, 13);
            at += new Vector3(1.5f, -10, -2) * up;
            weapon.root.localPosition = at;
            weapon.root.localRotation = Quaternion.Euler(up * 38, 0, up * (alone ? 24 : -24)) * turn;

            if (!fresh || state.sinceShot >= FlashTime) return;
            var burn = state.sinceShot / FlashTime;
            flash.gameObject.SetActive(true);
            flash.localPosition = at + turn * At(poses.muzzle) * poses.scale;
            flash.localRotation = Quaternion.Euler(0, 0, state.Gun.loaded * 97);
            flash.localScale = Vector3.one * (poses.flash * Mathf.Lerp(1, 0.6f, burn));
            fire.mainTextureOffset = new Vector2((int)(burn * 3) * 0.25f, 0);
        }

        /// For its picture: beating by itself, and wrung every few beats.
        void Exhibit()
        {
            var time = Time.unscaledTime;
            onShow.sinceBeat = time % PortraitBeat;
            onShow.sinceSqueeze = time % PortraitSqueeze;
            lamp.color = new Color(1, 0.95f, 0.88f);
            var heart = Get("Heart");
            heart.root.gameObject.SetActive(true);
            Vector3 at = new Vector3(0.7f, -0.9f + 0.12f * Mathf.Sin(time * 1.1f), 14.8f);
            var turn = Quaternion.Euler(2 * Mathf.Sin(time * 0.7f), 4 * Mathf.Sin(time * 0.5f), 2 * Mathf.Sin(time * 0.9f)) * Turn(heart.poses.idle);
            foreach (var paint in heart.paint) paint.SetColor("_BaseColor", Color.white);
            foreach (var soft in heart.soft) soft.renderingLayerMask = LitBy; // not by whatever burns in the level behind the menu
            Beat(heart, onShow, Color.white, ref at, ref turn);
            heart.root.localPosition = at;
            heart.root.localRotation = turn;
        }

        /// 1 at first, then swinging to rest at 0, a little past it each time.
        static float Spring(float t, float settle, float swing) => Mathf.Exp(-settle * t) * Mathf.Cos(swing * t);

        static void Put(Weapon weapon, string name, Vector3 by, Quaternion turn, bool gone)
        {
            if (!weapon.parts.TryGetValue(name, out var p)) return;
            p.part.localPosition = by + turn * p.at;
            p.part.localRotation = turn * p.turn;
            p.part.gameObject.SetActive(!gone);
        }

        /// Every shot throws it back, and the last one leaves it there until it's let go.
        static void Slide(Weapon weapon, Weapons state)
        {
            var slide = weapon.parts["Slide"];
            var rest = slide.part.localPosition;
            var back = state.Gun.loaded == 0 && (!state.Gun.Reloading || state.Gun.reloading < 0.79f * state.Rules(state.current).reload) ? 1 : state.Gun.Reloading ? 0 : 1 - Mathf.Clamp01((state.sinceShot - 0.02f) / 0.06f);
            slide.part.localPosition = new Vector3(rest.x, rest.y, Mathf.Min(rest.z, slide.at.z - 1.7f * back));
        }

        /// Out of the light and into ink.
        public static void Boil(Renderer look)
        {
            var paint = look.sharedMaterial.mainTexture;
            look.material = Kit.I.boil;
            look.material.mainTexture = paint;
            look.material.SetVector("_Middle", look.localBounds.center);
            // White bleeds a little into the paint beside it, so what has none isn't asked; and nothing crawls over its face.
            if (look.name.StartsWith("Fur") || look.name.StartsWith("Head")) look.material.SetFloat("_Painted", 0);
            if (look.name.StartsWith("Head")) look.material.SetFloat("_Lines", 0);
        }

        /// The club's head. It's drawn again eight times a second, it looks about, it blinks, its ears trail behind wherever you swing it,
        /// and it bites whatever you hit with it.
        void Haunt(Weapon weapon, Weapons state)
        {
            var time = Time.time;
            var drawing = (int)(time * 8) % 3 + 1;
            var shut = Mathf.Repeat(time, 4.1f) < 0.12f || Mathf.Repeat(time, 11.3f) < 0.12f;
            for (var k = 1; k <= 3; k++)
            {
                Put(weapon, "Fur" + k, Vector3.zero, Quaternion.identity, k != drawing);
                Put(weapon, "Eyes" + k, Vector3.zero, Quaternion.identity, k != drawing || shut);
            }
            // It stares, and now and then looks at something else.
            var glance = (int)(time / 0.9f);
            var to = Mathf.PerlinNoise(glance * 0.37f, 4) < 0.5f ? Vector3.zero : At(weapon.poses.across) * (0.7f * Mathf.PerlinNoise(glance * 1.7f, 9) - 0.35f) + Vector3.forward * (0.7f * Mathf.PerlinNoise(glance * 2.3f, 2) - 0.35f);
            Put(weapon, "Pupils", to, Quaternion.identity, shut);
            var lands = Kit.I.weapons.club.lands;
            // It pants. Swung, it opens wide, snaps shut as it lands, and chatters for a moment after.
            var gap = state.Swinging ? state.sinceSwing < lands ? 0.8f * Mathf.SmoothStep(0, 1, state.sinceSwing / (lands * 0.6f)) : 0 : state.sinceSwing < state.SwingTime + 0.5f ? 0.25f * Mathf.Abs(Mathf.Sin(time * 40)) : 0.3f + 0.1f * Mathf.Sin(time * 5);
            Put(weapon, "TeethTop", Vector3.forward * (gap * 0.4f), Quaternion.identity, false);
            Put(weapon, "TeethLow", Vector3.back * gap, Quaternion.identity, false);
            var way = (weapon.root.position - flungFrom) / Mathf.Max(Time.deltaTime, 1e-3f) - Game.I.Player.State.velocity;
            flungFrom = weapon.root.position;
            // Its own swing isn't in that: it turns about your hand.
            var tip = weapon.root.forward;
            way += (tip - pointed) * (18 / Mathf.Max(Time.deltaTime, 1e-3f));
            pointed = tip;
            flung = Vector3.Lerp(flung, Vector3.ClampMagnitude(way * -0.035f, 5) + weapon.root.right * (0.7f * Mathf.Sin(time * 2.3f)) + weapon.root.up * (0.5f * Mathf.Sin(time * 3.1f)), 1 - Mathf.Exp(-11 * Time.deltaTime));
            var middle = weapon.parts["Fur1"].part.GetComponent<Renderer>().localBounds.center;
            foreach (var paint in weapon.paint)
                if (paint.HasVector("_Bend"))
                {
                    paint.SetVector("_Bend", flung);
                    paint.SetVector("_Middle", middle); // one drawing across all its pieces
                }
        }
        /// Where the club was and which way it pointed, last frame, and how far that has flung its ears.
        Vector3 flungFrom, pointed, flung;

        /// The heart's top half pushes first, then the bottom, then the pipes swell. A squeeze wrings the lot.
        static void Beat(Weapon weapon, HeartRules heart, Color tint, ref Vector3 at, ref Quaternion turn)
        {
            static float Pulse(float t, float from, float peak, float to) => t < peak ? Mathf.SmoothStep(0, 1, Mathf.InverseLerp(from, peak, t)) : 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(peak, to, t));
            var low = heart.blood < Kit.I.heart.warnBelow;
            var strength = low ? 0.65f : 1;
            var beat = heart.sinceBeat * heart.bpm / 60;
            var squeeze = heart.sinceSqueeze < SqueezeTime ? Pulse(heart.sinceSqueeze / SqueezeTime, -0.2f, 0.3f, 1.05f) : 0;
            float atria = Pulse(beat, -0.02f, 0.1f, 0.3f) * strength, ventricles = Pulse(beat, 0.16f, 0.36f, 0.85f) * strength, vessels = Pulse(beat, 0.3f, 0.5f, 0.98f) * strength;
            // Stopped, it only twitches.
            if (heart.Flatlined) (atria, ventricles, vessels) = (0, 0.2f + 0.15f * Mathf.Sin(Time.time * 4.4f), 0);
            // Heaved up and wrung, hard enough to shake.
            at += new Vector3(0.12f * Mathf.Sin(Time.time * 95), 0.9f + 0.1f * Mathf.Sin(Time.time * 77), -0.7f) * squeeze;
            turn = Quaternion.Euler(-7 * squeeze, 0, 9 * squeeze) * turn;
            foreach (var soft in weapon.soft)
            {
                var hand = soft.name.StartsWith("HeartHand");
                for (var i = 0; i < soft.sharedMesh.blendShapeCount; i++)
                {
                    var shape = soft.sharedMesh.GetBlendShapeName(i);
                    soft.SetBlendShapeWeight(i, 100 * (shape[(shape.LastIndexOf('.') + 1)..] switch
                    {
                        "Atria" => atria * (1 - squeeze),
                        "Ventricles" => ventricles * (1 - squeeze),
                        "Vessels" => Mathf.Max(vessels, squeeze * 0.9f),
                        "Squeeze" => hand ? Mathf.Max(squeeze, ventricles * 0.12f) : squeeze,
                        _ => heart.Flatlined ? 1 - squeeze : 0, // Sag
                    }));
                }
                // It darkens as it empties.
                if (!hand) soft.material.SetColor("_BaseColor", tint * (heart.Flatlined ? new Color(0.55f, 0.5f, 0.56f) : low ? new Color(0.8f, 0.72f, 0.74f) : Color.white));
            }
        }

        /// Up and in from an elbow at your side.
        static void Reach(HeartRules heart, ref Vector3 at, ref Quaternion turn)
        {
            turn = Quaternion.Euler(-22, 14, 0) * turn;
            Wring(heart, ref at, ref turn);
        }

        /// Out at arm's length it's never still: it jumps with each beat, and a squeeze hauls it in to your chest and up, from
        /// where it swings back out.
        static void Wring(HeartRules heart, ref Vector3 at, ref Quaternion turn)
        {
            var jump = heart.Flatlined ? 0 : Mathf.Sin(Mathf.PI * Mathf.Clamp01((heart.sinceBeat * heart.bpm / 60 - 0.12f) / 0.45f));
            var t = heart.sinceSqueeze;
            var haul = Mathf.SmoothStep(0, 1, t / 0.09f) * (t < 0.16f ? 1 : Spring(t - 0.16f, 7, 11));
            at += new Vector3(0.12f, 0.3f, -0.15f) * jump + new Vector3(2.6f, 1.3f, -1.6f) * haul;
            turn = Quaternion.Euler(-3 * jump - 12 * haul, 10 * haul, -2 * jump - 20 * haul) * turn;
        }

        /// It has weight: it's left behind when you turn, run, dash and fall, swings past, and settles. The turning lags the
        /// moving, or it would all go as one stiff piece.
        /// `way`: -1 in the mirror. `loose`: how far it goes.
        void Sway(Game game, int way, float loose, ref Vector3 at, ref Quaternion turn)
        {
            var dt = Time.deltaTime;
            var player = game.Player;
            var state = player.State;
            var running = state.onGround && !state.sliding ? Movement.Flat(state.velocity).magnitude : 0;
            swayed = Mathf.MoveTowards(swayed, Mathf.Clamp01(running / 300), dt * 6);
            var pitch = player.Eye.eulerAngles.x;
            var yawed = dt > 0 ? Mathf.Clamp(way * Mathf.DeltaAngle(lastYaw, player.Yaw * Mathf.Rad2Deg) / dt / 400, -1, 1) : 0;
            var pitched = dt > 0 ? Mathf.Clamp(Mathf.DeltaAngle(lastPitch, pitch) / dt / 300, -1, 1) : 0;
            (lastYaw, lastPitch) = (player.Yaw * Mathf.Rad2Deg, pitch);

            // Where it would hang if you went on like this.
            var facing = Quaternion.Euler(0, -player.Yaw * Mathf.Rad2Deg, 0);
            var going = Vector3.ClampMagnitude(facing * Movement.Flat(state.velocity) / 600, 2);
            going.x *= way;
            var fall = state.onGround ? 0 : Mathf.Clamp(state.velocity.y / 900, -1, 1);
            var hang = new Vector3(-0.8f * going.x - 1.4f * yawed, 0.9f * pitched - 1.3f * fall, -0.5f * going.z);
            var tip = new Vector3(-7 * pitched - 7 * fall, -9 * yawed, -5 * going.x - 9 * yawed);
            if (state.sliding)
            {
                hang += new Vector3(-1.6f, -0.5f, -0.8f);
                tip += new Vector3(-4, 0, 20);
            }
            if (state.wall is { } wall)
            {
                var side = way * (facing * wall.plane.normal).x;
                hang += new Vector3(1.1f * side, 0.7f, -0.6f);
                tip += new Vector3(-6, 0, -13 * side);
            }
            // Landing drives it down.
            if (state.onGround && falling < -250)
            {
                var thud = Mathf.Clamp01(-falling / 1400);
                drifting.y -= 50 * thud;
                leaning.x += 170 * thud;
            }
            falling = state.onGround ? 0 : state.velocity.y;
            for (var left = Mathf.Min(dt, 0.1f); left > 0; left -= 1 / 240f)
            {
                var h = Mathf.Min(left, 1 / 240f);
                drifting += ((hang - drift) * 190 - drifting * 12) * h;
                drift += drifting * h;
                leaning += ((tip - lean) * 105 - leaning * 8.5f) * h;
                lean += leaning * h;
            }

            // A dip as each foot comes down, and over towards that foot.
            var step = player.Steps * Mathf.PI;
            var breath = Mathf.Sin(Time.time * 1.7f) * 0.15f;
            at += drift * loose + loose * swayed * new Vector3(Mathf.Cos(step) * 0.6f, Mathf.Cos(2 * step) * -0.2f, Mathf.Sin(2 * step) * 0.15f) + loose * new Vector3(Mathf.Sin(Time.time * 0.9f) * 0.13f, breath, 0);
            turn = Quaternion.Euler(Settings.Sway.Value * (lean + new Vector3(Mathf.Cos(2 * step - 0.5f) * 0.9f, Mathf.Cos(step - 0.7f) * 1.5f, Mathf.Cos(step - 0.9f) * -2) * swayed + new Vector3(Mathf.Sin(Time.time * 1.7f - 0.8f) * 1.1f, Mathf.Sin(Time.time * 0.9f - 0.6f) * 0.9f, Mathf.Sin(Time.time * 1.3f) * 1.2f))) * turn;
        }
    }
}
