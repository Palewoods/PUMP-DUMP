using System.Linq;
using UnityEditor;
using UnityEngine;

namespace PumpDump.EditorTools
{
    /// Pieces of a model that lie in the same plane are brought apart, or they flicker: see Parting. On its own, like
    /// Thinning, so changing it doesn't bring all the pictures in again.
    class Flush : AssetPostprocessor
    {
        public override uint GetVersion() => 1;

        void OnPostprocessModel(GameObject model)
        {
            if (!assetPath.StartsWith("Assets/Models/")) return;
            // What you hold is seen from a foot away, so a hair will do, and it's no particular number of units to the inch.
            var held = System.IO.File.Exists(System.IO.Path.ChangeExtension(assetPath, ".json"));
            foreach (var filter in model.GetComponentsInChildren<MeshFilter>())
            {
                var mesh = filter.sharedMesh;
                var size = mesh.bounds.size;
                var grain = held ? Mathf.Max(size.x, size.y, size.z) / 40 : 1 / Mathf.Abs(filter.transform.lossyScale.x);
                Vector3[] at = mesh.vertices, normals = mesh.normals;
                var corners = mesh.GetTriangles(0);
                // Triangles that share corners and a plane move together.
                var root = Enumerable.Range(0, at.Length).ToArray();
                int Find(int i) { while (root[i] != i) i = root[i] = root[root[i]]; return i; }
                var ways = new Vector3[corners.Length / 3];
                for (var t = 0; t < ways.Length; t++) ways[t] = Vector3.Cross(at[corners[t * 3 + 1]] - at[corners[t * 3]], at[corners[t * 3 + 2]] - at[corners[t * 3]]).normalized;
                // A corner of something rounded belongs to faces that point different ways: leave those be.
                var flat = new bool[ways.Length];
                for (var t = 0; t < ways.Length; t++)
                {
                    flat[t] = ways[t] != Vector3.zero;
                    for (var k = 0; k < 3; k++) flat[t] &= Vector3.Dot(normals[corners[t * 3 + k]], ways[t]) > 0.999f;
                    if (!flat[t]) continue;
                    root[Find(corners[t * 3])] = Find(corners[t * 3 + 1]);
                    root[Find(corners[t * 3 + 1])] = Find(corners[t * 3 + 2]);
                }
                var faces = Enumerable.Range(0, ways.Length).Where(t => flat[t]).GroupBy(t => Find(corners[t * 3])).ToArray();
                var lifts = Parting.Lifts(faces.Select(f => new Parting.Face
                {
                    pieces = f.Select(t => new[] { at[corners[t * 3]], at[corners[t * 3 + 1]], at[corners[t * 3 + 2]] }).ToArray(),
                    normal = ways[f.First()],
                    alike = f.Key,
                }).ToArray(), (held ? 0.012f : 0.2f) * grain, grain);
                if (lifts.All(l => l == 0)) continue;
                var by = faces.Select((f, i) => (f.Key, move: ways[f.First()] * lifts[i])).ToDictionary(m => m.Key, m => m.move);
                for (var i = 0; i < at.Length; i++)
                    if (by.TryGetValue(Find(i), out var move)) at[i] += move;
                mesh.vertices = at;
            }
        }
    }
}
