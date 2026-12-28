using UnityEditor;
using UnityEngine;

namespace PumpDump.EditorTools
{
    /// How our art comes in: hard pixels, nothing squashed.
    class Imports : AssetPostprocessor
    {
        // Bump it when these rules change, to bring everything in again.
        public override uint GetVersion() => 7;

        void OnPreprocessTexture()
        {
            var flat = assetPath.StartsWith("Assets/Sprites/") || assetPath.StartsWith("Assets/Interface/");
            if (!flat && !assetPath.StartsWith("Assets/Textures/") && !assetPath.StartsWith("Assets/Models/")) return;
            var t = (TextureImporter)assetImporter;
            t.filterMode = FilterMode.Point;
            t.npotScale = TextureImporterNPOTScale.None;
            t.textureCompression = TextureImporterCompression.Uncompressed;
            // The models' are big, and at 360 lines nobody can tell.
            if (assetPath.StartsWith("Assets/Models/")) t.textureCompression = TextureImporterCompression.CompressedHQ;
            t.maxTextureSize = 8192;
            t.mipmapEnabled = !flat;
            t.alphaIsTransparency = true;
            t.wrapMode = flat ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
            if (assetPath.EndsWith("_n.png"))
            {
                t.textureType = TextureImporterType.NormalMap;
                t.filterMode = FilterMode.Trilinear;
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
            var soft = System.Text.RegularExpressions.Regex.IsMatch(assetPath, "/(Hunter.|Zombie|Heart)[.]fbx$");
            m.animationType = soft ? ModelImporterAnimationType.Generic : ModelImporterAnimationType.None;
            m.avatarSetup = ModelImporterAvatarSetup.NoAvatar;
            m.globalScale = 1;
            m.useFileScale = true;
        }
    }
}
