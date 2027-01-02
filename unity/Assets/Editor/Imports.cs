using UnityEditor;
using UnityEngine;

namespace PumpDump.EditorTools
{
    /// How our art comes in: hard pixels, nothing squashed.
    class Imports : AssetPostprocessor
    {
        // Bump it when these rules change, to bring everything in again.
        public override uint GetVersion() => 12;

        void OnPreprocessTexture()
        {
            var flat = assetPath.StartsWith("Assets/Sprites/") || assetPath.StartsWith("Assets/Interface/");
            if (!flat && !assetPath.StartsWith("Assets/Textures/") && !assetPath.StartsWith("Assets/Models/")) return;
            var t = (TextureImporter)assetImporter;
            t.filterMode = FilterMode.Point;
            t.npotScale = TextureImporterNPOTScale.None;
            t.textureCompression = TextureImporterCompression.Uncompressed;
            // The models' are big, and at 360 lines nobody can tell.
            if (assetPath.StartsWith("Assets/Models/") || assetPath.EndsWith("_n.png") || assetPath.Contains("/Angel") || System.IO.File.Exists(assetPath.Replace(".png", "_n.png"))) t.textureCompression = TextureImporterCompression.CompressedHQ;
            t.maxTextureSize = 8192;
            // Only what you hold gets close enough for its shine and bumps to need more than this.
            if (System.Text.RegularExpressions.Regex.Match(assetPath, "^(Assets/Models/.*)_[mn][.]png$") is { Success: true } map && !System.IO.File.Exists(map.Groups[1].Value + ".json")) t.maxTextureSize = 1024;
            t.mipmapEnabled = !flat;
            t.alphaIsTransparency = true;
            t.wrapMode = flat ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
            if (assetPath.EndsWith("_n.png"))
            {
                t.textureType = TextureImporterType.NormalMap;
                t.filterMode = FilterMode.Trilinear;
            }
            // Or trees go thin and bald in the distance.
            if (System.Text.RegularExpressions.Regex.IsMatch(assetPath, "/(Sprig|Hedge|Tuft)[.]png$"))
            {
                t.mipMapsPreserveCoverage = true;
                t.alphaTestReferenceValue = 0.4f;
                t.wrapMode = TextureWrapMode.Clamp;
            }
            // How metal (red) and shiny (alpha) a model is: numbers, not a picture.
            if (assetPath.EndsWith("_m.png"))
            {
                t.sRGBTexture = false;
                t.alphaIsTransparency = false;
            }
        }

        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith("Assets/Music/")) return;
            // Unpacked as it plays, but not streamed: two of them have to stay in step.
            var a = (AudioImporter)assetImporter;
            var s = a.defaultSampleSettings;
            s.loadType = AudioClipLoadType.CompressedInMemory;
            s.compressionFormat = AudioCompressionFormat.Vorbis;
            s.quality = 0.7f;
            a.defaultSampleSettings = s;
        }

        void OnPreprocessModel()
        {
            if (!assetPath.StartsWith("Assets/Models/")) return;
            var m = (ModelImporter)assetImporter;
            m.importAnimation = false;
            m.importCameras = m.importLights = false;
            m.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            // With no rig at all, people and the heart come in as plain meshes that can't bend.
            var soft = System.Text.RegularExpressions.Regex.IsMatch(assetPath, "/(Hunter.|Devout.|Sailor|Deckhand|Medic|Constable|Riot|Inspector|Commuter.|Guard|Auditor|Manager|Handler|Stoker|Nick|Sister|SisterPush|Surgeon|Porter|Gasser|Doctor|Seymour|SeymourTakes|Thrasher|Morrow|Zombie|Dangling|Customer|Heart)[.]fbx$");
            m.animationType = soft ? ModelImporterAnimationType.Generic : ModelImporterAnimationType.None;
            m.avatarSetup = ModelImporterAvatarSetup.NoAvatar;
            m.globalScale = 1;
            m.useFileScale = true;
        }
    }
}

namespace PumpDump.EditorTools
{
    /// Thinner versions of every model for further off; the engine picks by how much of the difference would show.
    /// People are tens of thousands of triangles each, and a street has seventy of them. On its own, so changing
    /// it doesn't bring all the pictures in again.
    class Thinning : AssetPostprocessor
    {
        public override uint GetVersion() => 1;

        void OnPreprocessModel()
        {
            // Not what you hold: that's never far off.
            if (assetPath.StartsWith("Assets/Models/") && !System.IO.File.Exists(System.IO.Path.ChangeExtension(assetPath, ".json"))) ((ModelImporter)assetImporter).generateMeshLods = true;
        }
    }
}
