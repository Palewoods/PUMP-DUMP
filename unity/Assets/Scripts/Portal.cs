using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace PumpDump
{
    /// A doorway that leads somewhere it can't. You see the other side through it, and walking, shooting and falling through
    /// it all come out there, turned the way that one's turned and as much bigger as it's bigger.
    ///
    /// It faces out of the wall (its own forward) towards whoever's about to go in. Behind the wall there has to be room for
    /// as far as anybody moves in a tick, because for that long you're still on your way out of the other one.
    public class Portal : MonoBehaviour
    {
        /// How far behind the doorway the picture hangs: the eye gets right up to the doorway, and mustn't see past the edges.
        const float Back = 5;
        /// How many doorways deep to look, and how many pictures at most.
        const int Deep = 7, Most = 14;

        public static readonly List<Portal> All = new();

        /// Where it leads. Not always back.
        public Portal to;
        public Vector2 size;
        /// Told when you've come through this one.
        public System.Action used;
        Material look;
        Mesh sheet;

        static Camera lens;
        static readonly List<RenderTexture> pictures = new();
        static int taken;
        static readonly Plane[] sides = new Plane[6];

        public static Portal Put(Transform parent, Vector3 middle, Quaternion turn, Vector2 size)
        {
            var go = new GameObject("Portal");
            go.transform.SetParent(parent, false);
            go.transform.SetPositionAndRotation(middle, turn);
            var portal = go.AddComponent<Portal>();
            portal.size = size;
            // A little over the edge, where the wall hides it.
            float w = size.x / 2 + 3, h = size.y / 2 + 3;
            portal.sheet = new Mesh { vertices = new Vector3[] { new(-w, -h, -Back), new(w, -h, -Back), new(w, h, -Back), new(-w, h, -Back) }, triangles = new[] { 0, 1, 2, 0, 2, 3 } };
            portal.sheet.RecalculateBounds();
            go.AddComponent<MeshFilter>().sharedMesh = portal.sheet;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = portal.look = new Material(Kit.I.portal);
            r.shadowCastingMode = ShadowCastingMode.Off;
            return portal;
        }

        void OnEnable() => All.Add(this);
        void OnDisable() => All.Remove(this);
        void OnDestroy()
        {
            Destroy(look);
            Destroy(sheet);
        }

        /// How things are turned by going through, and how much bigger the other side is.
        public Quaternion Turn => to.transform.rotation * Quaternion.Euler(0, 180, 0) * Quaternion.Inverse(transform.rotation);
        public float Growth => to.size.y / size.y;
        /// Where a place this side is, going by the other.
        public Vector3 Beyond(Vector3 at) => to.transform.position + Turn * (at - transform.position) * Growth;

        // ---- going through ----

        /// Whether going from a place by `travel` goes in at the front of this one, and how much of the way there it is.
        public bool Crossed(Vector3 from, Vector3 travel, out float at)
        {
            at = 0;
            var out_ = transform.forward;
            float before = Vector3.Dot(from - transform.position, out_), after = before + Vector3.Dot(travel, out_);
            if (!to || before < 0 || after >= 0) return false;
            at = before / (before - after);
            var local = Quaternion.Inverse(transform.rotation) * (from + travel * at - transform.position);
            return Mathf.Abs(local.x) <= size.x / 2 && Mathf.Abs(local.y) <= size.y / 2;
        }

        /// The first one on the way, if there is one.
        public static Portal On(Vector3 from, Vector3 travel, out float at)
        {
            at = 1;
            Portal first = null;
            foreach (var portal in All)
                if (portal.Crossed(from, travel, out var here) && here <= at) (first, at) = (portal, here);
            return first;
        }

        /// For whatever's flying: on through any doorway in its way. Returns whether there was one.
        public static bool Carry(ref Vector3 at, ref Vector3 velocity, float dt)
        {
            if (All.Count == 0 || On(at, velocity * dt, out var along) is not { } portal) return false;
            at = portal.Beyond(at + velocity * (dt * along)) + portal.to.transform.forward;
            velocity = portal.Turn * velocity;
            return true;
        }

        // ---- seeing through ----

        /// The view through every doorway in sight, ready for the main camera. `you` is only seen from outside.
        public static void Draw(Camera main, Renderer you)
        {
            if (All.Count == 0) return;
            if (!lens)
            {
                lens = new GameObject("Portals").AddComponent<Camera>();
                lens.enabled = false;
                var extra = lens.GetUniversalAdditionalCameraData();
                (extra.renderPostProcessing, extra.dithering) = (false, false);
            }
            var pipeline = (UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline;
            var scale = pipeline.renderScale;
            int tall = Mathf.Max(1, (int)(Screen.height * scale)), wide = Mathf.Max(1, (int)(Screen.width * scale));
            if (pictures.Count == 0 || !pictures[0] || pictures[0].height != tall || pictures[0].width != wide)
            {
                foreach (var old in pictures) if (old) old.Release();
                pictures.Clear();
                for (var i = 0; i < Most; i++) pictures.Add(new RenderTexture(wide, tall, 24, RenderTextureFormat.ARGBHalf) { filterMode = FilterMode.Point, name = "Portal " + i });
            }
            (lens.fieldOfView, lens.aspect, lens.nearClipPlane, lens.farClipPlane, lens.cullingMask, lens.clearFlags, lens.backgroundColor) =
                (main.fieldOfView, main.aspect, 1, main.farClipPlane, main.cullingMask, main.clearFlags, main.backgroundColor);
            lens.allowHDR = true;
            pipeline.renderScale = 1;
            var shadow = you.shadowCastingMode;
            you.shadowCastingMode = ShadowCastingMode.On;
            taken = 0;
            // One that leads nowhere is only where another comes out.
            foreach (var portal in All) portal.GetComponent<Renderer>().enabled = portal.to;
            Look(main.transform.position, main.transform.rotation, 0, null, null, new Rect(-1, -1, 2, 2), Most);
            you.shadowCastingMode = shadow;
            pipeline.renderScale = scale;
            Halo.Face(main.transform.rotation);
        }

        /// The view from somewhere, `out_` of a doorway if there is one, `onto` a picture. `window`: how much of it shows, in clip space.
        /// `share`: how many pictures there are for everything past it, split evenly, so one long row of doorways can't use them up.
        static void Look(Vector3 eye, Quaternion turn, int depth, Portal out_, RenderTexture onto, Rect window, int share)
        {
            lens.ResetProjectionMatrix();
            var sees = lens.projectionMatrix * Matrix4x4.Scale(new Vector3(1, 1, -1)) * Matrix4x4.TRS(eye, turn, Vector3.one).inverse;
            var seen = new List<(Portal portal, RenderTexture picture)>();
            var ahead = new List<(Portal portal, Rect part)>();
            foreach (var portal in All.ToArray())
            {
                if (!portal.to || portal == out_) continue;
                if (portal.InSight(eye, sees, window, out_, out var part)) ahead.Add((portal, part));
            }
            // The biggest first, if there aren't enough to go round.
            ahead.Sort((a, b) => (b.part.width * b.part.height).CompareTo(a.part.width * a.part.height));
            for (var i = 0; i < ahead.Count; i++)
            {
                var (portal, part) = ahead[i];
                var mine = share / (ahead.Count - i);
                RenderTexture picture = null;
                if (depth < Deep && mine > 0)
                {
                    share -= mine;
                    picture = pictures[taken++];
                    Look(portal.Beyond(eye), portal.Turn * turn, depth + 1, portal.to, picture, part, mine - 1);
                }
                seen.Add((portal, picture));
            }
            foreach (var (portal, picture) in seen)
            {
                portal.look.SetFloat("_Blank", picture ? 0 : 1);
                portal.look.SetColor("_BaseColor", RenderSettings.fogColor);
                if (picture) portal.look.SetTexture("_BaseMap", picture);
            }
            if (!out_) return;
            lens.transform.SetPositionAndRotation(eye, turn);
            lens.ResetProjectionMatrix();
            // Nothing of what's between there and the doorway.
            var normal = out_.transform.forward;
            var plane = new Plane(normal, out_.transform.position);
            var from = lens.worldToCameraMatrix;
            var n = from.MultiplyVector(normal);
            lens.projectionMatrix = lens.CalculateObliqueMatrix(new Vector4(n.x, n.y, n.z, -Vector3.Dot(from.MultiplyPoint(plane.normal * -plane.distance), n)));
            lens.targetTexture = onto;
            Halo.Face(turn);
            lens.Render();
        }

        /// How much of the window it's in, if any: in front, on the screen, and with nothing solid in the way.
        bool InSight(Vector3 eye, Matrix4x4 sees, Rect window, Portal out_, out Rect part)
        {
            part = window;
            if (Vector3.Dot(eye - transform.position, transform.forward) <= 0) return false;
            float x0 = 9, y0 = 9, x1 = -9, y1 = -9;
            var behind = 0;
            for (var i = 0; i < 4; i++)
            {
                var corner = transform.TransformPoint(new Vector3((i & 1) == 0 ? -size.x / 2 : size.x / 2, i < 2 ? -size.y / 2 : size.y / 2, 0));
                var c = sees * new Vector4(corner.x, corner.y, corner.z, 1);
                if (c.w < 1)
                {
                    behind++;
                    continue;
                }
                (x0, x1, y0, y1) = (Mathf.Min(x0, c.x / c.w), Mathf.Max(x1, c.x / c.w), Mathf.Min(y0, c.y / c.w), Mathf.Max(y1, c.y / c.w));
            }
            if (behind == 4) return false;
            if (behind == 0)
            {
                part = Rect.MinMaxRect(Mathf.Max(x0, window.xMin), Mathf.Max(y0, window.yMin), Mathf.Min(x1, window.xMax), Mathf.Min(y1, window.yMax));
                if (part.width <= 0 || part.height <= 0) return false;
            }
            for (var i = 0; i < 9; i++)
            {
                var spot = transform.TransformPoint(new Vector3((i % 3 - 1) * 0.44f * size.x, (i / 3 - 1) * 0.44f * size.y, 2));
                var start = eye;
                if (out_ && new Plane(out_.transform.forward, out_.transform.position).Raycast(new Ray(eye, spot - eye), out var enter)) start = eye + (spot - eye).normalized * (enter + 0.5f);
                if (World.Clear(start, spot)) return true;
            }
            return false;
        }
    }
}
