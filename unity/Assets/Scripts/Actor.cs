using UnityEngine;

namespace PumpDump
{
    /// A character's body: turns its bones to run, aim, flinch and fall. The model already holds its gun,
    /// so only the legs, spine and head (and coat tails) move.
    [DefaultExecutionOrder(-10)] // before anything that puts a hand of theirs somewhere
    public class Actor : MonoBehaviour
    {
        enum J { Hips, Spine, Chest, Head, ThighL, ShinL, FootL, ThighR, ShinR, FootR, TailBL, TailBR, TailFL, TailFR, Count }

        struct Bone
        {
            public Transform transform;
            /// Resting turns in the body's own space.
            public Quaternion parentRest, rest;
        }

        public float speed;
        public bool grounded = true, sliding;
        /// How low it stands, and how many degrees wider than usual.
        public float crouch = 1, spread;
        /// Degrees up.
        public float aim;
        /// 0..1, faded by whoever sets them.
        public float kick, flinch, brace;
        /// Seconds since it died, or negative.
        public float dead = -1;

        readonly Bone[] bones = new Bone[(int)J.Count];
        /// Pitch (positive leans forwards), yaw, roll, and spin about its own length first. Degrees.
        readonly Vector4[] turns = new Vector4[(int)J.Count], shown = new Vector4[(int)J.Count];
        Vector3 hips, shift, shownShift;
        float phase, coat;
        SkinnedMeshRenderer skin, glimpse, shield;
        readonly System.Collections.Generic.List<Transform> holes = new();
        Material[] looks;

        void Awake()
        {
            foreach (var piece in GetComponentsInChildren<SkinnedMeshRenderer>())
            {
                if (piece.name == "Shield") shield = piece;
                else skin = piece;
                piece.updateWhenOffscreen = true; // the pose moves well outside the resting bounds
            }
            looks = skin.materials; // this body's own copies
            var root = Quaternion.Inverse(transform.rotation);
            foreach (var t in GetComponentsInChildren<Transform>())
                for (var j = J.Hips; j < J.Count; j++)
                    if (t.name == j.ToString())
                        bones[(int)j] = new Bone { transform = t, rest = root * t.rotation, parentRest = root * t.parent.rotation };
            hips = transform.InverseTransformPoint(bones[0].transform.position);
        }

        /// A material on this body by part of its name, for glows.
        public Material Look(string name) => System.Array.Find(looks, m => m.name.Contains(name));

        /// Turn white for a moment.
        public void Flash(float amount)
        {
            foreach (var m in looks) if (!m.name.Contains("glow_")) m.SetColor("_EmissionColor", Color.white * amount);
        }

        /// Shown through walls, in the kit's red: the same body again over the top.
        public bool Seen
        {
            set
            {
                if (!glimpse)
                {
                    if (!value) return;
                    glimpse = new GameObject("Glimpse").AddComponent<SkinnedMeshRenderer>();
                    glimpse.transform.SetParent(skin.transform, false);
                    (glimpse.sharedMesh, glimpse.bones, glimpse.rootBone, glimpse.updateWhenOffscreen) = (skin.sharedMesh, skin.bones, skin.rootBone, true);
                    var all = new Material[looks.Length];
                    System.Array.Fill(all, Kit.I.seen);
                    glimpse.sharedMaterials = all;
                    glimpse.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                }
                glimpse.enabled = value;
            }
        }

        /// The shield as it's held this moment, in the world.
        Mesh Plate()
        {
            var plate = new Mesh();
            shield.BakeMesh(plate, true);
            var all = plate.vertices;
            var facing = plate.normals;
            for (var i = 0; i < all.Length; i++) (all[i], facing[i]) = (shield.transform.TransformPoint(all[i]), shield.transform.TransformDirection(facing[i]).normalized);
            (plate.vertices, plate.normals) = (all, facing);
            plate.RecalculateBounds();
            return plate;
        }

        /// So many more holes in the front of the shield.
        public void Hole(int many)
        {
            if (!shield || !shield.enabled) return;
            var plate = Plate();
            var all = plate.vertices;
            var facing = plate.normals;
            Destroy(plate);
            for (int tries = 0; many > 0 && tries < 200; tries++)
            {
                var i = Random.Range(0, all.Length);
                if (Vector3.Dot(facing[i], transform.forward) < 0.7f) continue;
                var hole = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                DestroyImmediate(hole.GetComponent<Collider>());
                hole.GetComponent<Renderer>().sharedMaterial = Kit.I.black;
                hole.transform.SetPositionAndRotation(all[i], Quaternion.LookRotation(facing[i]));
                hole.transform.localScale = new Vector3(Random.Range(1.1f, 1.9f), Random.Range(1.1f, 1.9f), 0.3f);
                hole.transform.SetParent(bones[(int)J.Chest].transform, true);
                holes.Add(hole.transform);
                many--;
            }
        }

        /// Out of its hand, holes and all.
        public void Disarm(Vector3 push)
        {
            if (!shield || !shield.enabled) return;
            var plate = Plate();
            var middle = plate.bounds.center;
            plate.vertices = System.Array.ConvertAll(plate.vertices, v => v - middle);
            plate.RecalculateBounds();
            var piece = new GameObject("Shield");
            piece.transform.position = middle;
            piece.AddComponent<MeshFilter>().sharedMesh = plate;
            piece.AddComponent<MeshRenderer>().sharedMaterials = shield.sharedMaterials;
            foreach (var hole in holes) hole.SetParent(piece.transform, true);
            holes.Clear();
            shield.enabled = false;
            Fx.I.Throw(piece.transform, middle, push, 14);
            Destroy(piece);
        }

        void Set(J j, float pitch, float yaw = 0, float roll = 0, float spin = 0) => turns[(int)j] = new Vector4(pitch, yaw, roll, spin);

        void LateUpdate()
        {
            var dt = Time.deltaTime;
            phase += dt * Cadence(speed) * Mathf.PI;
            shift = Vector3.zero;
            if (dead >= 0) Fall(Mathf.Clamp01(dead / 0.75f));
            else if (!grounded) Air();
            else if (sliding) Slide();
            else if (speed > 30) Run();
            else Stand();
            if (dead < 0)
            {
                turns[(int)J.Chest] += new Vector4(-aim * 0.75f - 9 * kick - 14 * flinch + 5 * brace, 14 * flinch, 0, 0);
                turns[(int)J.Head] += new Vector4(-aim * 0.2f + 6 * kick - 12 * flinch, 10 * flinch, 6 * brace, 0);
            }

            var ease = 1 - Mathf.Exp(-(dead >= 0 ? 30 : 18) * dt);
            shownShift = Vector3.Lerp(shownShift, shift, ease);
            for (var i = 0; i < bones.Length; i++)
            {
                shown[i] = Vector4.Lerp(shown[i], turns[i], ease);
                var b = bones[i];
                if (!b.transform) continue;
                var t = shown[i];
                var turn = Quaternion.AngleAxis(t.y, Vector3.up) * Quaternion.AngleAxis(t.x, Vector3.right) * Quaternion.AngleAxis(t.z, Vector3.forward) * Quaternion.AngleAxis(t.w, Vector3.up);
                b.transform.localRotation = Quaternion.Inverse(b.parentRest) * turn * b.rest;
            }
            bones[0].transform.position = transform.TransformPoint(hips + shownShift);
        }

        /// Steps a second at this speed. Going faster is mostly longer steps, as in life: 2.6 at a hunter's run, 3.3 at yours,
        /// never as many as 4.2.
        public static float Cadence(float speed) => 4.2f * speed / (speed + 170);

        void Stand()
        {
            var b = Mathf.Sin(Time.time * 2.2f + transform.position.x);
            // Left foot forward, knees bent, weight low. blender/characters.py stance() is the same pose.
            var c = crouch;
            Set(J.Hips, 3 * c, 10);
            Set(J.Spine, 2 * c, -6);
            Set(J.Chest, 1.2f * b, -4);
            Set(J.Head, -3 * c - 0.8f * b);
            Set(J.ThighL, -37 * c, 0, -6 - spread);
            Set(J.ShinL, 38 * c);
            Set(J.FootL, -4 * c, 0, 6 + spread);
            Set(J.ThighR, 10 * c, 0, 9 + spread);
            Set(J.ShinR, 28 * c);
            Set(J.FootR, -24 * c, 0, -6 - spread);
            Tails(9, 0);
            Set(J.TailFL, -33 * c);
            shift.y = -3.2f * c * c + 0.2f * b;
        }

        void Run()
        {
            var reach = Mathf.Lerp(14, 46, speed / 420);
            var lean = Mathf.Lerp(3, 13, speed / 600);
            float s = Mathf.Sin(phase), c = Mathf.Cos(phase);
            Set(J.Hips, lean * 0.3f, 5 * s);
            Set(J.Spine, lean * 0.5f, -4 * s);
            Set(J.Chest, lean * 0.4f, -3 * s);
            Set(J.Head, -lean * 0.9f, 2 * s);
            Leg(J.ThighL, s, c, reach);
            Leg(J.ThighR, -s, -c, reach);
            Tails(speed * 0.05f + 6 * Mathf.Sin(phase * 2), 14 * s);
            shift.y = 1.3f * c * c - 1.6f;
        }

        void Leg(J thigh, float s, float c, float reach)
        {
            Set(thigh, -reach * s - 8);
            Set(thigh + 1, 16 + reach * (Mathf.Max(0, c) + 0.25f * Mathf.Max(0, -s)));
            Set(thigh + 2, -6 - 16 * Mathf.Max(0, s) + 14 * Mathf.Max(0, -s));
        }

        void Air()
        {
            Set(J.Hips, 0);
            Set(J.Spine, 2);
            Set(J.Chest, 6);
            Set(J.Head, -6);
            Set(J.ThighL, -48, 0, -4);
            Set(J.ShinL, 62);
            Set(J.FootL, 18);
            Set(J.ThighR, -8, 0, 4);
            Set(J.ShinR, 34);
            Set(J.FootR, 24);
            Tails(34 + 5 * Mathf.Sin(Time.time * 14), 0);
            shift.y = 1;
        }

        void Slide()
        {
            Set(J.Hips, -34);
            Set(J.Spine, 8);
            Set(J.Chest, 20);
            Set(J.Head, 6);
            Set(J.ThighL, -52);
            Set(J.ShinL, 18);
            Set(J.FootL, 0);
            Set(J.ThighR, -26);
            Set(J.ShinR, 74);
            Set(J.FootR, 0);
            Tails(16, 0);
            shift.y = -16;
        }

        void Tails(float back, float swing)
        {
            coat = Mathf.Lerp(coat, back, 1 - Mathf.Exp(-8 * Time.deltaTime));
            Set(J.TailBL, coat - swing * 0.4f);
            Set(J.TailBR, coat + swing * 0.4f);
            Set(J.TailFL, -coat * 0.35f - swing);
            Set(J.TailFR, -coat * 0.35f + swing);
        }

        /// Shot dead: thrown back, knees go, and down on their side.
        void Fall(float t)
        {
            float drop = Mathf.SmoothStep(0, 1, (t - 0.15f) / 0.7f);
            float snap = Mathf.SmoothStep(0, 1, t / 0.2f) * (1 - Mathf.SmoothStep(0, 1, (t - 0.4f) / 0.5f));
            Set(J.Hips, -86 * drop, 0, 0, -78 * drop);
            Set(J.Spine, -14 * snap - 3 * drop, 10 * snap);
            Set(J.Chest, -22 * snap + 10 * drop, 16 * snap, 6 * drop);
            Set(J.Head, -24 * snap + 10 * drop, -22 * drop);
            Set(J.ThighL, -34 * snap - 30 * drop, 0, -10 * drop);
            Set(J.ShinL, 44 * snap + 40 * drop);
            Set(J.FootL, 20 * drop);
            Set(J.ThighR, -20 * snap - 6 * drop, 0, 8 * drop);
            Set(J.ShinR, 30 * snap + 14 * drop);
            Set(J.FootR, 24 * drop);
            shift = new Vector3(0, -27.5f * Mathf.Pow(drop, 1.25f) + 2 * snap, -8 * drop);
        }
    }
}
