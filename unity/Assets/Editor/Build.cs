using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace PumpDump.EditorTools
{
    /// Everything the project needs that isn't code or art: materials, the kit, the pipeline, the scene
    /// and the settings, all made from here so they can be made again. Then the game itself.
    public static class Build
    {
        const string Materials = "Assets/Materials/", Data = "Assets/Data/", Where = "Build/PUMP&DUMP.exe";

        [MenuItem("PUMP&DUMP/Build kit")]
        public static void Kit()
        {
            Project();
            Pipeline();
            Models();
            Gather();
            Scene();
            AssetDatabase.SaveAssets();
            Debug.Log("KIT DONE");
        }

        [MenuItem("PUMP&DUMP/Build the game")]
        public static void Player()
        {
            Kit();
            var report = BuildPipeline.BuildPlayer(new[] { "Assets/Scenes/Main.unity" }, Where, BuildTarget.StandaloneWindows64, BuildOptions.None);
            Debug.Log($"PLAYER {report.summary.result}: {report.summary.totalErrors} errors, {report.summary.totalSize >> 20} MB");
            if (Application.isBatchMode && report.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded) EditorApplication.Exit(1);
        }

        // ---- settings ----

        static void Project()
        {
            PlayerSettings.companyName = "Palewoods";
            PlayerSettings.productName = "PUMP&DUMP";
            PlayerSettings.bundleVersion = "0.6.0";
            PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Editor/Icon.png") }, IconKind.Any);
            PlayerSettings.colorSpace = ColorSpace.Linear;
            PlayerSettings.runInBackground = true;
            PlayerSettings.resizableWindow = true;
            PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow;
            PlayerSettings.SplashScreen.showUnityLogo = false;
            PlayerSettings.SplashScreen.show = false;
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone, ScriptingImplementation.Mono2x);
            Set("ProjectSettings/ProjectSettings.asset", ("activeInputHandler", 1));
            Set("ProjectSettings/TimeManager.asset", ("Fixed Timestep", 1f / 60), ("Maximum Allowed Timestep", 0.1f));
            var tags = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0]);
            var layers = tags.FindProperty("layers");
            layers.GetArrayElementAtIndex(World.Layer).stringValue = "World";
            layers.GetArrayElementAtIndex(Held.Layer).stringValue = "Held";
            layers.GetArrayElementAtIndex(Fx.DebrisLayer).stringValue = "Debris";
            tags.ApplyModifiedPropertiesWithoutUndo();
            Physics.gravity = Vector3.down * 900;
            // Bits only bounce off the level.
            for (var i = 0; i < 32; i++) Physics.IgnoreLayerCollision(Fx.DebrisLayer, i, i != World.Layer);
        }

        static void Set(string path, params (string name, object value)[] all) => Set(AssetDatabase.LoadAllAssetsAtPath(path)[0], all);

        static void Set(UnityEngine.Object thing, params (string name, object value)[] all)
        {
            var o = new SerializedObject(thing);
            foreach (var (name, value) in all)
            {
                var p = o.FindProperty(name) ?? throw new ArgumentException($"{thing} has no {name}");
                switch (value)
                {
                    case float f when p.propertyType == SerializedPropertyType.Float: p.floatValue = f; break;
                    // The fixed timestep is kept as a fraction in newer versions.
                    case float f: p.FindPropertyRelative("m_Count").longValue = (long)(f * 141120000); break;
                    case int i: p.intValue = i; break;
                    case bool b: p.boolValue = b; break;
                    case Vector3 v: p.vector3Value = v; break;
                    default: throw new ArgumentException(name);
                }
            }
            o.ApplyModifiedPropertiesWithoutUndo();
        }

        static T Asset<T>(string path, Func<T> make) where T : UnityEngine.Object
        {
            var found = AssetDatabase.LoadAssetAtPath<T>(path);
            if (found) return found;
            Directory.CreateDirectory(Path.GetDirectoryName(path)!);
            AssetDatabase.CreateAsset(make(), path);
            return AssetDatabase.LoadAssetAtPath<T>(path);
        }

        static void Pipeline()
        {
            var renderer = Asset("Assets/Settings/Renderer.asset", () =>
            {
                var data = ScriptableObject.CreateInstance<UniversalRendererData>();
                data.postProcessData = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
                return data;
            });
            renderer.renderingMode = RenderingMode.ForwardPlus;
            EditorUtility.SetDirty(renderer);
            var pipeline = Asset("Assets/Settings/Pipeline.asset", () => UniversalRenderPipelineAsset.Create(renderer));
            pipeline.supportsHDR = true;
            pipeline.msaaSampleCount = 1;
            pipeline.upscalingFilter = UpscalingFilterSelection.Point;
            pipeline.shadowDistance = 3800;
            pipeline.shadowCascadeCount = 4;
            pipeline.mainLightShadowmapResolution = 4096;
            pipeline.shadowDepthBias = 1.2f;
            pipeline.shadowNormalBias = 1.2f;
            Set(pipeline, ("m_SoftShadowsSupported", true), ("m_SupportsLightLayers", true), ("m_Cascade4Split", new Vector3(0.07f, 0.2f, 0.48f)), ("m_MainLightRenderingMode", 1), ("m_AdditionalLightsRenderingMode", 1));
            EditorUtility.SetDirty(pipeline);
            GraphicsSettings.defaultRenderPipeline = pipeline;
            for (var i = 0; i < QualitySettings.names.Length; i++)
            {
                QualitySettings.SetQualityLevel(i);
                QualitySettings.renderPipeline = pipeline;
                QualitySettings.vSyncCount = 1;
                QualitySettings.anisotropicFiltering = AnisotropicFiltering.Disable;
            }

            Asset(Data + "Look.asset", () => ScriptableObject.CreateInstance<VolumeProfile>());
            var look = AssetDatabase.LoadAssetAtPath<VolumeProfile>(Data + "Look.asset");
            T Part<T>() where T : VolumeComponent
            {
                if (look.TryGet<T>(out var part)) return part;
                part = look.Add<T>(true);
                AssetDatabase.AddObjectToAsset(part, look);
                return part;
            }
            var bloom = Part<Bloom>();
            bloom.active = false; // nothing glows past its own edge but what has a glow drawn round it
            Part<Tonemapping>().mode.Override(TonemappingMode.Neutral);
            Part<Vignette>().intensity.Override(0.22f);
            var grade = Part<ColorAdjustments>();
            grade.contrast.Override(8);
            grade.saturation.Override(6);
            EditorUtility.SetDirty(look);
        }

        // ---- materials ----

        static Texture2D Texture(string path) => AssetDatabase.LoadAssetAtPath<Texture2D>(path) ?? throw new FileNotFoundException(path);

        static Material Look(string name, string shader)
        {
            var m = Asset(Materials + name + ".mat", () => new Material(Shader.Find(shader)));
            m.shader = Shader.Find(shader);
            EditorUtility.SetDirty(m);
            return m;
        }

        /// A model's paint. The ones not yet made simple still have a picture of their shine beside it.
        static Material Paint(string name, string texture)
        {
            if (!File.Exists($"Assets/Models/{texture}_m.png"))
            {
                var plain = Look(name, "PumpDump/Model");
                plain.SetTexture("_BaseMap", Texture($"Assets/Models/{texture}.png"));
                plain.SetColor("_BaseColor", Color.white);
                plain.SetColor("_EmissionColor", Color.black);
                return plain;
            }
            var m = Look(name, "Universal Render Pipeline/Lit");
            m.SetTexture("_BaseMap", Texture($"Assets/Models/{texture}.png"));
            m.SetTexture("_MetallicGlossMap", Texture($"Assets/Models/{texture}_m.png"));
            m.EnableKeyword("_METALLICSPECGLOSSMAP");
            if (AssetDatabase.LoadAssetAtPath<Texture2D>($"Assets/Models/{texture}_n.png") is { } bumps && bumps)
            {
                m.SetTexture("_BumpMap", bumps);
                m.EnableKeyword("_NORMALMAP");
            }
            m.SetFloat("_Smoothness", 1);
            m.SetColor("_BaseColor", Color.white);
            // On but black, so a hit can turn it white.
            m.EnableKeyword("_EMISSION");
            m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
            m.SetColor("_EmissionColor", Color.black);
            return m;
        }

        static Material Glowing(string name, string texture, Color colour)
        {
            var m = Look(name, "Universal Render Pipeline/Lit");
            m.SetTexture("_BaseMap", Texture($"Assets/Models/{texture}.png"));
            m.SetTexture("_EmissionMap", Texture($"Assets/Models/{texture}.png"));
            m.SetColor("_BaseColor", Color.black);
            m.EnableKeyword("_EMISSION");
            m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
            m.SetColor("_EmissionColor", colour);
            return m;
        }

        static void Models()
        {
            foreach (var path in Directory.GetFiles("Assets/Models", "*.fbx").Select(p => p.Replace('\\', '/')))
            {
                var name = Path.GetFileNameWithoutExtension(path);
                if (name.StartsWith("Found")) name = name[5..]; // the same gun without hands, so the same paint
                var importer = (ModelImporter)AssetImporter.GetAtPath(path);
                var changed = false;
                // By now they're either our own materials or the ones Unity made up from the file.
                var looks = AssetDatabase.LoadAssetAtPath<GameObject>(path).GetComponentsInChildren<Renderer>().SelectMany(r => r.sharedMaterials).Where(m => m).Distinct();
                foreach (var look in looks)
                {
                    var full = look.name;
                    var glow = full.IndexOf("glow_", StringComparison.Ordinal);
                    var cut = full.IndexOf("cut_", StringComparison.Ordinal);
                    var ours = cut >= 0 ? Leaves(full[(cut + 4)..].Split('.')[0]) : glow < 0 ? Paint(name, name) : full[glow..] switch
                    {
                        "glow_lamp" => Glowing($"{name}_glow_lamp", name, new Color(4.2f, 3, 1.6f)),
                        "glow_window" => Glowing($"{name}_glow_window", name, new Color(1.9f, 1.35f, 0.75f)),
                        "glow_cold" => Glowing($"{name}_glow_cold", name, new Color(2.1f, 2.4f, 2.5f)),
                        "glow_eye" => Glowing($"{name}_glow_eye", name, new Color(3, 2.4f, 0.8f)),
                        "glow_muzzle" => Glowing($"{name}_glow_muzzle", name, new Color(1.5f, 0.5f, 0.1f)),
                        _ => Glowing($"{name}_glow_fire", name, new Color(4.5f, 1.8f, 0.5f)),
                    };
                    // Not by name: the file's own is often called the same, and has no shine map.
                    if (look == ours) continue;
                    importer.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), full), ours);
                    changed = true;
                }
                if (changed) importer.SaveAndReimport();
            }
        }

        static Material Surface(string name, float smooth, float metal = 0)
        {
            var m = Look(name, "PumpDump/World");
            m.SetTexture("_BaseMap", Texture($"Assets/Textures/{name}.png"));
            // The ones with bumps cover 256 units, twice what the rest do.
            var bumps = AssetDatabase.LoadAssetAtPath<Texture2D>($"Assets/Textures/{name}_n.png");
            m.SetTextureScale("_BaseMap", Vector2.one * (bumps ? 0.5f : 1));
            return m;
        }

        /// Cut-out pictures of leaves, the same from both sides.
        static Material Leaves(string name)
        {
            var m = Mark(name, 0.05f);
            m.enableInstancing = true;
            return m;
        }

        static Material Flat(string name, string texture, bool added = false, Color? colour = null, bool solid = false)
        {
            var m = Look(name, "PumpDump/Flat");
            m.SetTexture("_BaseMap", texture == null ? null : Texture($"Assets/Textures/{texture}.png"));
            m.SetColor("_BaseColor", colour ?? Color.white);
            m.SetFloat("_SrcBlend", (float)(solid ? BlendMode.One : BlendMode.SrcAlpha));
            m.SetFloat("_DstBlend", (float)(solid ? BlendMode.Zero : added ? BlendMode.One : BlendMode.OneMinusSrcAlpha));
            m.SetFloat("_ZWrite", solid ? 1 : 0);
            m.SetFloat("_Fade", added ? 1 : 0);
            m.renderQueue = (int)(solid ? RenderQueue.Geometry : RenderQueue.Transparent);
            return m;
        }

        /// A mark left on a surface: lit, cut out, and wet if it's blood.
        static Material Mark(string name, float smooth)
        {
            var m = Look(name, "Universal Render Pipeline/Lit");
            m.SetTexture("_BaseMap", Texture($"Assets/Textures/{name}.png"));
            m.SetFloat("_Smoothness", smooth);
            m.SetFloat("_AlphaClip", 1);
            m.SetFloat("_Cutoff", 0.4f);
            m.SetFloat("_Cull", 0);
            m.EnableKeyword("_ALPHATEST_ON");
            m.renderQueue = (int)RenderQueue.AlphaTest;
            return m;
        }

        // ---- the kit ----

        static void Gather()
        {
            var kit = Asset("Assets/Resources/Kit.asset", () => ScriptableObject.CreateInstance<Kit>());
            GameObject Model(string name) => AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Models/{name}.fbx") ?? throw new FileNotFoundException(name);
            T[] All<T>(string folder, string pattern) where T : UnityEngine.Object => Directory.GetFiles(folder, pattern).Select(p => AssetDatabase.LoadAssetAtPath<T>(p.Replace('\\', '/'))).ToArray();

            kit.movement = Asset(Data + "Movement.asset", () => ScriptableObject.CreateInstance<MovementTuning>());
            kit.weapons = Asset(Data + "Weapons.asset", () => ScriptableObject.CreateInstance<WeaponsTuning>());
            kit.heart = Asset(Data + "Heart.asset", () => ScriptableObject.CreateInstance<HeartTuning>());
            kit.look = AssetDatabase.LoadAssetAtPath<VolumeProfile>(Data + "Look.asset");
            kit.sounds = All<AudioClip>("Assets/Audio", "*.wav");
            kit.music = All<AudioClip>("Assets/Music", "*.ogg");
            kit.hunters = new[] { Model("HunterA"), Model("HunterB"), Model("HunterC"), Model("HunterD"), Model("HunterE"), Model("HunterF"), Model("HunterG"), Model("HunterH"), Model("DevoutA"), Model("DevoutB"), Model("Sailor"), Model("Deckhand"), Model("Medic"), Model("Constable"), Model("Riot"), Model("Inspector"), Model("CommuterA"), Model("CommuterB"), Model("Guard"), Model("Auditor"), Model("Manager"), Model("Handler"), Model("Stoker"), Model("Nick"), Model("Sister"), Model("Surgeon"), Model("Porter"), Model("Gasser"), Model("Doctor") };
            kit.morrow = Model("Morrow");
            kit.thrasher = Model("Thrasher");
            kit.zombie = Model("Zombie");
            kit.dummy = Model("Dummy");
            kit.gibs = Model("Gibs");
            kit.rocket = Model("RocketShot");
            kit.bits = Model("Bits");
            var people = new[] { "HunterA", "HunterB", "HunterC", "HunterD", "HunterE", "HunterF", "HunterG", "HunterH", "DevoutA", "DevoutB", "Sailor", "Deckhand", "Medic", "Constable", "Riot", "Inspector", "CommuterA", "CommuterB", "Guard", "Auditor", "Manager", "Handler", "Stoker", "Nick", "Sister", "Surgeon", "Porter", "Gasser", "Doctor", "Thrasher", "Morrow", "Zombie", "Dummy", "Gibs", "RocketShot", "Bits" };
            // A model with poses written beside it is one you hold.
            kit.held = All<TextAsset>("Assets/Models", "*.json").Select(poses => new Kit.HeldAsset { name = poses.name, model = Model(poses.name), poses = poses }).ToArray();
            kit.props = All<GameObject>("Assets/Models", "*.fbx").Where(m => !people.Contains(m.name) && !kit.held.Any(h => h.name == m.name)).ToArray();

            kit.pictures = new[]
            {
                Surface("Asphalt", 0.3f), Surface("Ballast", 0.12f), Surface("Brick", 0.22f), Surface("Concrete", 0.2f), Surface("Corrugated", 0.38f, 0.2f), Surface("Grating", 0.5f, 0.7f), Surface("Hazard", 0.4f, 0.2f), Surface("Grass", 0.06f), Surface("Dirt", 0.08f),
                Surface("Hull", 0.5f, 0.15f), Surface("Deck", 0.42f, 0.1f), Surface("Cabin", 0.45f), Surface("Tiles", 0.62f), Surface("Marble", 0.75f), Surface("Slabs", 0.55f), Surface("Carpet", 0.06f),
                Surface("Wall", 0.2f), Surface("Ceiling", 0.1f), Surface("Veneer", 0.45f), Surface("Weave", 0.06f), Surface("White", 0.4f), Surface("Lino", 0.55f), Surface("Mint", 0.65f), Surface("Plaster", 0.15f),
                Surface("Paving", 0.28f), Surface("Planks", 0.22f), Surface("Plates", 0.5f, 0.65f), Surface("Roof", 0.25f),
                Surface("Door", 0.35f), Surface("Shutter", 0.45f, 0.5f), Surface("WindowDark", 0.85f, 0.4f),
                Flat("WindowLit", "WindowLit", colour: new Color(1.7f, 1.35f, 0.9f), solid: true), Surface("Billboard", 0.3f), Flat("Angel", "Angel", solid: true),
                Flat("SignBar", "SignBar", colour: Color.white * 1.5f, solid: true), Flat("SignMeat", "SignMeat", colour: Color.white * 1.5f, solid: true), Flat("SignPawn", "SignPawn", colour: Color.white * 1.5f, solid: true),
            };
            var angel = Array.Find(kit.pictures, m => m.name == "Angel"); // drawn, like the paper, and cut out
            angel.SetFloat("_Fade", 2);
            angel.SetFloat("_Cutoff", 0.5f);
            angel.mainTextureScale = Vector2.one / 4;
            kit.shade = Flat("Shade", null);
            kit.paper = Flat("Paper", null, colour: Color.white * 0.93f, solid: true);
            kit.black = Flat("Black", null, colour: Color.black, solid: true);
            foreach (var drawn in new[] { kit.paper, kit.black }) drawn.SetFloat("_Fade", 2);
            kit.portal = Look("Portal", "PumpDump/Portal");
            kit.tuft = Leaves("Tuft");
            kit.puff = Flat("Puff", "Puff");
            kit.burst = Flat("Burst", "Burst");
            kit.drop = Flat("Drop", null, colour: new Color(0.3f, 0.004f, 0.03f)); // plain squares
            kit.explosion = Flat("Explosion", "Explosion", colour: Color.white * 1.7f);
            kit.flame = Flat("Flame", "Flame", colour: Color.white * 1.9f);
            kit.spray = Flat("Sparks", "Sparks", true, Color.white * 2.2f);
            kit.tracer = Flat("Tracer", "Tracer", true, Color.white * 2.5f);
            kit.slug = Flat("Slug", "Slug", colour: Color.white * 2);
            kit.slug.mainTextureScale = new Vector2(0.25f, 1);
            kit.muzzle = Flat("Muzzle", "Muzzle", colour: Color.white * 2.2f);
            kit.muzzle.mainTextureScale = new Vector2(0.25f, 1);
            kit.glow = Flat("Glow", "Glow", true);
            kit.pulse = Flat("Pulse", "Pulse");
            kit.beacon = Flat("Beacon", "Beam", true);
            kit.seen = Look("Seen", "PumpDump/Seen");
            kit.splat = Mark("Splat", 0.1f);
            kit.splat.SetFloat("_SpecularHighlights", 0); // in a well-lit room the shine on it was pink
            kit.splat.EnableKeyword("_SPECULARHIGHLIGHTS_OFF");
            kit.hole = Mark("Hole", 0.2f);
            kit.sky = Look("Sky", "PumpDump/Sky");
            kit.sea = Look("Sea", "PumpDump/Sea");
            kit.rain = Flat("Rain", null, colour: new Color(0.62f, 0.7f, 0.8f, 0.4f));
            kit.bolt = Flat("Bolt", null, true, new Color(5, 6, 8));

            kit.art = All<Texture2D>("Assets/Interface", "*.png").Append(Texture("Assets/Textures/Glow.png")).Append(Texture("Assets/Textures/Streaks.png")).ToArray();
            kit.fonts = AssetDatabase.LoadAssetAtPath<TextAsset>("Assets/Interface/Fonts.json");
            EditorUtility.SetDirty(kit);
        }

        static void Scene()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            // Fog on here, or the build leaves out the shaders that have it.
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            var eye = new GameObject("Camera", typeof(Camera), typeof(AudioListener)) { tag = "MainCamera" };
            var camera = eye.GetComponent<Camera>();
            camera.clearFlags = CameraClearFlags.Skybox;
            var extra = camera.GetUniversalAdditionalCameraData();
            extra.renderPostProcessing = true;
            extra.dithering = false;
            new GameObject("Game", typeof(Game));
            Directory.CreateDirectory("Assets/Scenes");
            EditorSceneManager.SaveScene(scene, "Assets/Scenes/Main.unity");
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene("Assets/Scenes/Main.unity", true) };
        }
    }
}
