using System.Collections.Generic;
using UnityEngine;

namespace PumpDump
{
    /// Everything that flashes, sprays or splatters. Lives in the level's scene, so it goes with it.
    public class Fx : MonoBehaviour
    {
        public static Fx I { get; private set; }
        public const int DebrisLayer = 9;

        const int MaxSplats = 220, MaxDebris = 90;

        ParticleSystem puffs, blood, sparks, explosions;
        readonly List<Light> lights = new();
        readonly List<(Light light, float left, float time, float power)> flashes = new();
        readonly List<(LineRenderer line, float left)> tracers = new();
        readonly Queue<GameObject> splats = new(), debris = new();
        Mesh quad;
        Material[] splatLooks;

        public static void Create() => new GameObject("Effects").AddComponent<Fx>();

        void Awake()
        {
            I = this;
            var kit = Kit.I;
            puffs = Particles("Puffs", kit.puff, 4, 0.25f);
            blood = Particles("Blood", kit.blood, 1, 0);
            sparks = Particles("Sparks", kit.tracer, 1, 0);
            explosions = Particles("Explosions", kit.explosion, 8, 0);
            quad = Resources.GetBuiltinResource<Mesh>("Quad.fbx");
            splatLooks = new Material[4];
            for (var i = 0; i < 4; i++)
            {
                splatLooks[i] = new Material(kit.splat) { mainTextureScale = new Vector2(0.25f, 1), mainTextureOffset = new Vector2(i * 0.25f, 0) };
            }
        }

        ParticleSystem Particles(string name, Material look, int frames, float grow)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform);
            var p = go.AddComponent<ParticleSystem>();
            p.Stop();
            var main = p.main;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.maxParticles = 3000;
            main.gravityModifier = name is "Blood" or "Sparks" ? 1 : 0;
            var emission = p.emission;
            emission.enabled = false;
            var shape = p.shape;
            shape.enabled = false;
            if (frames > 1)
            {
                var sheet = p.textureSheetAnimation;
                sheet.enabled = true;
                sheet.numTilesX = frames;
            }
            var size = p.sizeOverLifetime;
            size.enabled = true;
            size.size = new ParticleSystem.MinMaxCurve(1, name switch
            {
                "Explosions" => AnimationCurve.Linear(0, 1, 1, 1),
                "Puffs" => AnimationCurve.Linear(0, 1 - grow, 1, 1),
                _ => AnimationCurve.Linear(0, 1, 1, 0.25f),
            });
            var r = go.GetComponent<ParticleSystemRenderer>();
            r.sharedMaterial = look;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            p.Play();
            return p;
        }

        static void Emit(ParticleSystem p, Vector3 at, Vector3 velocity, float size, float life, Color colour, float spin = 0) => p.Emit(new ParticleSystem.EmitParams
        {
            position = at, velocity = velocity, startSize = size, startLifetime = life, startColor = colour, rotation = spin,
        }, 1);

        public void Dust(Vector3 at, Vector3 normal)
        {
            Emit(puffs, at + normal * 3, normal * 30, Random.Range(14, 22), 0.4f, new Color(0.62f, 0.55f, 0.47f), Random.value * 360);
            for (var i = 0; i < 4; i++) Emit(sparks, at + normal, (normal + Random.insideUnitSphere * 0.9f) * Random.Range(120, 330), 2, 0.25f, new Color(1, 0.75f, 0.35f));
        }

        public void Smoke(Vector3 at, float size = 14) =>
            Emit(puffs, at, Vector3.up * 18 + Random.insideUnitSphere * 10, size, 0.55f, new Color(0.42f, 0.38f, 0.37f), Random.value * 360);

        /// Square drops thrown along `direction`, and splats on whatever's behind.
        public void Blood(Vector3 at, Vector3 direction, int amount)
        {
            for (var i = 0; i < amount; i++)
                Emit(blood, at + Random.insideUnitSphere * 5, (direction * 0.9f + Random.insideUnitSphere + Vector3.up * 0.35f) * Random.Range(80, 420), Random.Range(2.5f, 7), Random.Range(0.35f, 0.8f), Color.Lerp(new Color(0.75f, 0.04f, 0.03f), new Color(0.42f, 0.01f, 0.02f), Random.value));
            var rays = 1 + amount / 14;
            for (var i = 0; i < rays; i++)
            {
                var way = i % 2 == 0 ? direction + Random.insideUnitSphere * 0.5f : Vector3.down + Random.insideUnitSphere * 0.7f;
                if (World.CastRay(at, way.normalized * 260, out var hit)) Splat(hit.point, hit.normal, Random.Range(26, 58) * (0.7f + amount / 60f));
            }
        }

        void Splat(Vector3 at, Vector3 normal, float size)
        {
            GameObject go;
            if (splats.Count >= MaxSplats) go = splats.Dequeue();
            else
            {
                go = new GameObject("Splat");
                go.transform.SetParent(transform);
                go.AddComponent<MeshFilter>().sharedMesh = quad;
                var r = go.AddComponent<MeshRenderer>();
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.sharedMaterial = splatLooks[Random.Range(0, 4)];
            }
            splats.Enqueue(go);
            go.transform.SetPositionAndRotation(at + normal * Random.Range(0.3f, 0.8f), Quaternion.LookRotation(-normal) * Quaternion.Euler(0, 0, Random.value * 360));
            go.transform.localScale = Vector3.one * size;
        }

        public void Explosion(Vector3 at, float radius)
        {
            Emit(explosions, at, Vector3.up * 30, radius * 1.7f, 0.5f, Color.white, Random.Range(0, 4) * 90);
            for (var i = 0; i < 5; i++) Emit(explosions, at + Random.insideUnitSphere * radius * 0.5f, Random.insideUnitSphere * 60, radius * Random.Range(0.4f, 0.8f), Random.Range(0.3f, 0.55f), Color.white, Random.value * 360);
            for (var i = 0; i < 22; i++) Emit(sparks, at, Random.insideUnitSphere * 900 + Vector3.up * 250, 5, Random.Range(0.3f, 0.7f), new Color(1, 0.6f, 0.2f));
            for (var i = 0; i < 6; i++) Emit(puffs, at + Random.insideUnitSphere * radius * 0.4f, Random.insideUnitSphere * 60 + Vector3.up * 70, radius * 0.5f, Random.Range(0.8f, 1.3f), new Color(0.2f, 0.18f, 0.18f), Random.value * 360);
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
                line.startColor = line.endColor = new Color(1, 0.85f, 0.45f);
                line.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            line.enabled = true;
            line.startWidth = 0.7f;
            line.endWidth = 1.6f;
            var control = from + aimed * (Vector3.Distance(from, to) * 0.5f);
            line.positionCount = 7;
            for (var i = 0; i < 7; i++)
            {
                var t = i / 6f;
                line.SetPosition(i, Vector3.Lerp(Vector3.Lerp(from, control, t), Vector3.Lerp(control, to, t), t));
            }
            tracers.Add((line, 0.06f));
        }

        /// The ring of the Pulse perk: a skirt of dust rushing outwards.
        public void Pulse(Vector3 feet, float radius)
        {
            for (var i = 0; i < 48; i++)
            {
                var way = Quaternion.Euler(0, i * 7.5f, 0) * Vector3.forward;
                Emit(puffs, feet + Vector3.up * 14 + way * 20, way * radius * 2.6f, 34, 0.38f, new Color(0.75f, 0.05f, 0.07f), Random.value * 360);
            }
            Flash(feet + Vector3.up * 40, new Color(1, 0.1f, 0.1f), radius * 2, 0.3f, 3);
        }

        /// Someone comes apart.
        public void Gib(Vector3 feet, Vector3 direction)
        {
            var middle = feet + Vector3.up * 42;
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

        public void Casing(string which, Vector3 at, Vector3 velocity) => Throw(Kit.I.bits.transform.Find(which), at, velocity, 3);

        void Update()
        {
            var dt = Time.deltaTime;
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
