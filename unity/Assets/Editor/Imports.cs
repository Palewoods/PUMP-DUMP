using UnityEditor;
using UnityEngine;

namespace PumpDump.EditorTools
{
    /// How our art comes in: hard pixels, nothing squashed.
    class Imports : AssetPostprocessor
    {
        // Bump it when these rules change, to bring everything in again.
        public override uint GetVersion() => 4;

        void OnPreprocessTexture()
        {
            var flat = assetPath.StartsWith("Assets/Sprites/") || assetPath.StartsWith("Assets/Interface/");
            if (!flat && !assetPath.StartsWith("Assets/Textures/") && !assetPath.StartsWith("Assets/Models/")) return;
            var t = (TextureImporter)assetImporter;
            t.filterMode = FilterMode.Point;
            t.npotScale = TextureImporterNPOTScale.None;
            t.textureCompression = TextureImporterCompression.Uncompressed;
            t.maxTextureSize = 8192;
            t.mipmapEnabled = !flat;
            t.alphaIsTransparency = true;
            t.wrapMode = flat ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
            // How metal (red) and shiny (alpha) a model is: numbers, not a picture.
            if (assetPath.EndsWith("_m.png"))
            {
                t.sRGBTexture = false;
                t.alphaIsTransparency = false;
            }
        }

        void OnPreprocessModel()
        {
            if (!assetPath.StartsWith("Assets/Models/")) return;
            var m = (ModelImporter)assetImporter;
            m.importAnimation = false;
            m.importCameras = m.importLights = false;
            m.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            // With no rig at all, people come in as plain meshes that can't bend.
            var person = System.Text.RegularExpressions.Regex.IsMatch(assetPath, "/(Hunter.|Zombie)[.]fbx$");
            m.animationType = person ? ModelImporterAnimationType.Generic : ModelImporterAnimationType.None;
            m.avatarSetup = ModelImporterAvatarSetup.NoAvatar;
            m.globalScale = 1;
            m.useFileScale = true;
        }
    }
}
