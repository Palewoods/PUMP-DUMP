using System.Collections.Generic;
using UnityEngine;

namespace PumpDump
{
    /// Everything that flashes, sprays or splatters. Lives in the level's scene, so it goes with it.
    public class Fx : MonoBehaviour
    {
        public static Fx I { get; private set; }
        public const int DebrisLayer = 9;

        const int MaxSplats = 220, MaxHoles = 120, MaxDebris = 90, MaxNails = 80;

        ParticleSystem puffs, drops, bursts, sprays, sparks, explosions, flames;
        readonly List<Light> lights = new();
        readonly List<(Light light, float left, float time, float power)> flashes = new();
        readonly List<(LineRenderer line, float left)> tracers = new();
        readonly Queue<GameObject> debris = new(), nails = new();
        readonly Queue<MeshRenderer> splats = new(), holes = new();
        Mesh quad;
        Material[] splatLooks, holeLooks;
        MeshRenderer ring;
        float ringLeft, ringSize;

        public static void Create() => new GameObject("Effects").AddComponent<Fx>();

        void Awake()
        {
            I = this;
            var kit = Kit.I;
            puffs = Particles("Puffs", kit.puff, 4, 2, 0.75f, 1);
            bursts = Particles("Bursts", kit.burst, 5, 2, 0.8f, 1);
            sprays = Particles("Sprays", kit.spray, 4, 1, 1, 1);
            explosions = Particles("Explosions", kit.explosion, 4, 4, 1, 1);
            flames = Particles("Flames", kit.flame, 4, 2, 0.8f, 1);
            drops = Particles("Drops", kit.drop, 4, 1, 1, 0.4f, flying: true);
            sparks = Particles("Sparks", kit.tracer, 1, 1, 1, 0.25f, flying: true);
            quad = Resources.GetBuiltinResource<Mesh>("Quad.fbx");
            splatLooks = Cut(kit.splat, 6);
            holeLooks = Cut(kit.hole, 4);
            ring = Quad("Pulse");
            ring.sharedMaterial = kit.pulse;
            ring.enabled = false;
        }

        /// One material for each picture in a strip.
        static Material[] Cut(Material strip, int count)
        {
            var looks = new Material[count];
            for (var i = 0; i < count; i++)
                looks[i] = new Material(strip) { mainTextureScale = new Vector2(1f / count, 1), mainTextureOffset = new Vector2((float)i / count, 0) };
            return looks;
        }

        MeshRenderer Quad(string name)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform);
            go.AddComponent<MeshFilter>().sharedMesh = quad;
            var r = go.AddComponent<MeshRenderer>();
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return r;
        }

        public ParticleSystem Particles(string name, Material look, int columns, int rows, float from, float to, bool flying = false)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform);
            var p = go.AddComponent<ParticleSystem>();
            p.Stop();
            var main = p.main;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.maxParticles = 3000;
            main.gravityModifier = flying ? 1 : 0;
            var emission = p.emission;
            emission.enabled = false;
            var shape = p.shape;
            shape.enabled = false;
            if (columns > 1)
            {
                var sheet = p.textureSheetAnimation;
                sheet.enabled = true;
                sheet.numTilesX = columns;
                sheet.numTilesY = rows;
                if (flying)  // each keeps the one shape it's given
                {
                    sheet.startFrame = new ParticleSystem.MinMaxCurve(0, 0.999f);
                    sheet.frameOverTime = 0;
                }
            }
            var size = p.sizeOverLifetime;
            size.enabled = true;
            size.size = new ParticleSystem.MinMaxCurve(1, AnimationCurve.Linear(0, from, 1, to));
            var r = go.GetComponent<ParticleSystemRenderer>();
            if (flying)
            {
                r.renderMode = ParticleSystemRenderMode.Stretch;
                r.lengthScale = 1.6f;
                r.velocityScale = 0.02f;
                r.maxParticleSize = 0.03f; // of the screen: one in your face is still a drop, not a wall
            }
            r.sharedMaterial = look;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            p.Play();
            return p;
        }

        public static void Emit(ParticleSystem p, Vector3 at, Vector3 velocity, float size, float life, Color colour, float spin = 0) => p.Emit(new ParticleSystem.EmitParams
        {
            position = at, velocity = velocity, startSize = size, startLifetime = life, startColor = colour, rotation = spin,
        }, 1);

        /// Fire and smoke are lit from the upper left, so they only lean a little.
        static float Lean => Random.Range(-25f, 25f);

        /// Told of every bullet that hits the level, and where.
        public System.Action<Vector3> struck;

        /// A bullet hitting the level.
        public void Dust(Vector3 at, Vector3 normal, bool metal = false)
        {
            struck?.Invoke(at);
            Mark(holes, MaxHoles, holeLooks[Random.Range(0, 2) + (metal ? 2 : 0)], at, normal, Random.Range(6, 9), Random.value * 360);
            Emit(sprays, at + normal * 2, Vector3.zero, metal ? 34 : 20, 0.16f, Color.white, Random.value * 360);
            if (!metal) Emit(puffs, at + normal * 3, normal * 30, Random.Range(18, 28), 0.5f, new Color(0.8f, 0.72f, 0.62f), Lean);
            for (var i = 0; i < 4; i++) Emit(sparks, at + normal, (normal + Random.insideUnitSphere * 0.9f) * Random.Range(120, 330), 2, 0.25f, Color.white);
        }

        public void Smoke(Vector3 at, float size = 14) =>
            Emit(puffs, at, Vector3.up * 18 + Random.insideUnitSphere * 10, size * 1.4f, 0.6f, new Color(0.6f, 0.55f, 0.53f), Lean);

        /// Something you shouldn't be breathing in.
        public void Vapour(Vector3 at, float size) =>
            Emit(puffs, at, Vector3.up * 9 + Random.insideUnitSphere * 14, size, 1.3f, new Color(0.5f, 0.85f, 0.6f, 0.45f), 0);

        /// One lick of it.
        public void Fire(Vector3 at, float size, float life) =>
            Emit(flames, at + Vector3.up * size * 0.3f, Vector3.up * 40 + Random.insideUnitSphere * 10, size, life, Color.white, Lean * 0.5f);

        /// A wet burst, drops thrown along `direction`, and splats on whatever's behind.
        /// `size`: less than 1 for right in front of your eyes, where a drop's as big as a door.
        public void Blood(Vector3 at, Vector3 direction, int amount, float size = 1)
        {
            if (!Settings.Blood.On) return;
            if (Settings.Blood.Value < 2) amount /= 3;
            Emit(bursts, at, direction * 40, (24 + amount * 0.9f) * size, 0.32f, Color.white, Random.value * 360);
            for (var i = 0; i < amount; i++)
                Emit(drops, at + Random.insideUnitSphere * 5, (direction * 0.9f + Random.insideUnitSphere + Vector3.up * 0.35f) * Random.Range(80, 420), Random.Range(2, 5.5f) * size, Random.Range(0.35f, 0.8f), Color.white);
            var rays = 1 + amount / 14;
            for (var i = 0; i < rays; i++)
            {
                var way = i % 2 == 0 ? direction + Random.insideUnitSphere * 0.5f : Vector3.down + Random.insideUnitSphere * 0.7f;
                if (World.CastRay(at, way.normalized * 260, out var hit)) Splat(hit.point, hit.normal, Random.Range(30, 62) * (0.7f + amount / 60f));
            }
        }

        /// On a wall the big ones run down it: the last two pictures, kept upright.
        void Splat(Vector3 at, Vector3 normal, float size)
        {
            var runs = Mathf.Abs(normal.y) < 0.4f && size > 36;
            Mark(splats, MaxSplats, splatLooks[runs ? Random.Range(4, 6) : Random.Range(0, 4)], at, normal, size, runs ? Random.Range(-6f, 6f) : Random.value * 360);
        }

        /// A picture left on a surface. Past `most` of them the oldest is moved.
        void Mark(Queue<MeshRenderer> all, int most, Material look, Vector3 at, Vector3 normal, float size, float spin)
        {
            var mark = all.Count >= most ? all.Dequeue() : Quad(look.name);
            all.Enqueue(mark);
            mark.sharedMaterial = look;
            mark.transform.SetPositionAndRotation(at + normal * Random.Range(0.3f, 0.8f), Quaternion.LookRotation(-normal) * Quaternion.Euler(0, 0, spin));
            mark.transform.localScale = Vector3.one * size;
        }

        public void Explosion(Vector3 at, float radius)
        {
            Emit(explosions, at, Vector3.up * 30, radius * 2, 0.75f, Color.white, Lean);
            for (var i = 0; i < 3; i++) Emit(explosions, at + Random.insideUnitSphere * radius * 0.6f, Random.insideUnitSphere * 60, radius * Random.Range(0.6f, 1), Random.Range(0.45f, 0.7f), Color.white, Lean);
            for (var i = 0; i < 22; i++) Emit(sparks, at, Random.insideUnitSphere * 900 + Vector3.up * 250, 5, Random.Range(0.3f, 0.7f), Color.white);
            for (var i = 0; i < 6; i++) Emit(puffs, at + Random.insideUnitSphere * radius * 0.4f, Random.insideUnitSphere * 60 + Vector3.up * 70, radius * 0.8f, Random.Range(0.9f, 1.5f), new Color(0.3f, 0.27f, 0.26f), Lean);
            Flash(at, new Color(1, 0.55f, 0.2f), radius * 6, 0.4f, 4);
        }

        /// A light that's gone in a moment. `power` is its brightness a hundred units away.
        public void Flash(Vector3 at, Color colour, float range, float time, float power)
        {
            var light = lights.Find(l => !l.enabled);
            if (!light)
            {
                light = new GameObject("Flash").AddComponent<Light>();
                light.transform.SetParent(transform);
                light.type = LightType.Point;
                lights.Add(light);
            }
            light.enabled = true;
            light.transform.position = at;
            light.color = colour;
            light.range = range;
            light.intensity = Bright(power);
            flashes.Add((light, time, time, power));
        }

        /// Light falls off with the square of the distance, and our units are inches.
        public static float Bright(float atAHundred) => atAHundred * 100 * 100;

        /// A bullet's streak. If the aim assist bent the shot it sets off along `aimed` and curves round.
        public void Tracer(Vector3 from, Vector3 aimed, Vector3 to)
        {
            LineRenderer line = null;
            for (var i = 0; i < tracers.Count; i++)
                if (tracers[i].left <= 0)
                {
                    line = tracers[i].line;
                    tracers.RemoveAt(i);
                    break;
                }
            if (!line)
            {
                line = new GameObject("Tracer").AddComponent<LineRenderer>();
                line.transform.SetParent(transform);
                line.sharedMaterial = Kit.I.tracer;
                line.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            line.enabled = true;
            line.widthMultiplier = 3;  // the picture itself is thin and tapers
            var control = from + aimed * (Vector3.Distance(from, to) * 0.5f);
            line.positionCount = 7;
            for (var i = 0; i < 7; i++)
            {
                var t = i / 6f;
                line.SetPosition(i, Vector3.Lerp(Vector3.Lerp(from, control, t), Vector3.Lerp(control, to, t), t));
            }
            tracers.Add((line, 0.06f));
        }

        const float RingTime = 0.4f;

        /// The Pulse perk: a ring of blood mist rushing out along the ground.
        public void Pulse(Vector3 feet, float radius)
        {
            ringLeft = RingTime;
            ringSize = radius * 2.3f;
            ring.enabled = true;
            ring.transform.SetPositionAndRotation(feet + Vector3.up * 6, Quaternion.Euler(90, Random.value * 360, 0));
            for (var i = 0; i < 16; i++)
            {
                var way = Quaternion.Euler(0, i * 22.5f, 0) * Vector3.forward;
                Emit(puffs, feet + Vector3.up * 14 + way * 20, way * radius * 2.4f, 44, 0.4f, new Color(0.85f, 0.08f, 0.1f), Lean);
            }
            Flash(feet + Vector3.up * 40, new Color(1, 0.1f, 0.1f), radius * 2, 0.3f, 3);
        }

        /// Someone comes apart.
        public void Gib(Vector3 feet, Vector3 direction)
        {
            var middle = feet + Vector3.up * 42;
            if (!Settings.Blood.On)
            {
                Smoke(middle, 60);
                return;
            }
            Blood(middle, direction, 70);
            Blood(middle, Vector3.up, 40);
            foreach (Transform piece in Kit.I.gibs.transform)
                for (var n = piece.name.StartsWith("Meat") || piece.name == "Boot" ? 2 : 1; n > 0; n--)
                    Throw(piece, middle + Random.insideUnitSphere * 14, direction * Random.Range(120, 420) + Random.insideUnitSphere * 260 + Vector3.up * Random.Range(180, 480), 12);
            Sfx.At("Splat", middle);
        }

        /// Toss a copy of a model piece into the world; it tumbles, settles and later goes.
        public void Throw(Transform piece, Vector3 at, Vector3 velocity, float life)
        {
            if (debris.Count >= MaxDebris && debris.Dequeue() is { } old && old) Destroy(old);
            var go = new GameObject(piece.name) { layer = DebrisLayer };
            go.transform.SetParent(transform);
            go.transform.SetPositionAndRotation(at, Random.rotation);
            var look = Instantiate(piece.gameObject, go.transform);
            look.transform.localPosition = Vector3.zero;
            var bounds = look.GetComponent<MeshFilter>().sharedMesh.bounds;
            var box = go.AddComponent<BoxCollider>();
            box.size = Vector3.Max(look.transform.localRotation * Vector3.Scale(bounds.size, look.transform.localScale), Vector3.one * -1e3f);
            box.size = new Vector3(Mathf.Abs(box.size.x), Mathf.Abs(box.size.y), Mathf.Abs(box.size.z)) * 0.8f;
            var body = go.AddComponent<Rigidbody>();
            body.linearVelocity = velocity;
            body.maxAngularVelocity = 30;
            body.angularVelocity = Random.insideUnitSphere * 18;
            debris.Enqueue(go);
            Destroy(go, life * Random.Range(0.8f, 1.2f));
        }

        /// Stuck where it went in, until there are too many.
        public void Nail(Vector3 at, Vector3 way)
        {
            if (nails.Count >= MaxNails && nails.Dequeue() is { } old && old) Destroy(old);
            var nail = new GameObject("Nail");
            nail.transform.SetParent(transform);
            nail.transform.SetPositionAndRotation(at, Quaternion.LookRotation(way) * Quaternion.Euler(Random.Range(-18, 18), Random.Range(-18, 18), 0));
            nail.transform.localScale = Vector3.one * 2.4f; // true to size it would be a single pixel
            Instantiate(Kit.I.bits.transform.Find("Nail").gameObject, nail.transform).transform.localPosition = Vector3.zero;
            nails.Enqueue(nail);
        }

        public void Casing(string which, Vector3 at, Vector3 velocity) => Throw(Kit.I.bits.transform.Find(which), at, velocity, 3);

        void Update()
        {
            var dt = Time.deltaTime;
            if (ringLeft > 0)
            {
                ringLeft -= dt;
                var t = 1 - Mathf.Max(0, ringLeft / RingTime);
                ring.transform.localScale = Vector3.one * (ringSize * Mathf.Sqrt(t) + 1);
                ring.material.SetColor("_BaseColor", new Color(1, 1, 1, 1 - t * t));
                ring.enabled = ringLeft > 0;
            }
            for (var i = flashes.Count - 1; i >= 0; i--)
            {
                var f = flashes[i];
                f.left -= dt;
                if (f.left <= 0)
                {
                    f.light.enabled = false;
                    flashes.RemoveAt(i);
                    continue;
                }
                f.light.intensity = Bright(f.power) * (f.left / f.time);
                flashes[i] = f;
            }
            for (var i = 0; i < tracers.Count; i++)
            {
                var (line, left) = tracers[i];
                if (left <= 0) continue;
                tracers[i] = (line, left - dt);
                if (left - dt <= 0) line.enabled = false;
            }
        }
    }
}
