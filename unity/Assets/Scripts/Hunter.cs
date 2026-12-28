using UnityEngine;

namespace PumpDump
{
    /// A human with a rifle, out to put the zombie down. They move with the player's own movement code,
    /// slowed down and without the tricks. Once one sees you it closes in, keeps its distance and
    /// strafes, and fires slow glowing slugs; its muzzle glows brighter just before each. No
    /// pathfinding: they head straight for where they last saw you and hop when stuck.
    public class Hunter : Target
    {
        const float Full = 120, RespawnTime = 10;
        const float SightRange = 3500, KeepAway = 900, TooClose = 350;
        const float AttackCooldown = 1.8f, Windup = 0.55f, StrafeTime = 1.6f;
        /// How much they lead a moving target: 0 where you are, 1 where you'll be.
        const float Lead = 0.5f;
        /// One hit this hard, or any violent death, and they come apart.
        const float GibDamage = 110;
        static readonly Vector3 Eye = new(0, 64, 0);
        /// Butcher, soldier, docker, fisherman: where his gun ends (as in blender/characters.py), and how he stands.
        static readonly (Vector3 muzzle, float crouch, float spread)[] Builds =
        {
            (new(3.5f, 48, 38), 0.5f, 6), (new(0.5f, 56, 42), 1.25f, 0), (new(0.5f, 58, 41), 0.85f, 2), (new(0.5f, 55, 42), 0.8f, 0),
        };

        static MovementTuning tuning;

        Actor body;
        Vector3 muzzleAt;
        Material muzzleGlow;
        Light warning;
        MovementState state;
        Vector3 previous, post, lastSeen;
        float yaw, startYaw, health, cooldown, strafe, strafeTimer, stuck, flash, quirk;
        float windup = -1, deadFor = -1;
        bool alerted, respawns;

        public override bool Alive => deadFor < 0;
        public override Vector3 Feet => state.position;

        /// The level's `index`th hunter, which picks its looks.
        public static Hunter Spawn(Vector3 post, float yaw, int index, bool respawns)
        {
            var go = new GameObject("Hunter " + index);
            go.transform.position = post;
            var hunter = go.AddComponent<Hunter>();
            hunter.half = new Vector3(13, 37, 10);
            hunter.body = Instantiate(Kit.I.hunters[index % Kit.I.hunters.Length], go.transform).AddComponent<Actor>();
            (hunter.muzzleAt, hunter.body.crouch, hunter.body.spread) = Builds[index % Kit.I.hunters.Length];
            hunter.muzzleGlow = hunter.body.Look("glow_muzzle");
            hunter.warning = new GameObject("Warning").AddComponent<Light>();
            hunter.warning.transform.SetParent(go.transform, false);
            hunter.warning.transform.localPosition = hunter.muzzleAt + Vector3.forward * 6;
            hunter.warning.color = new Color(1, 0.45f, 0.12f);
            hunter.warning.range = 260;
            hunter.post = post;
            hunter.startYaw = yaw;
            hunter.quirk = index * 0.618034f % 1;
            hunter.strafe = index % 2 == 0 ? 1 : -1;
            hunter.respawns = respawns;
            hunter.Stand();
            return hunter;
        }

        void Stand()
        {
            state = MovementState.At(post);
            previous = lastSeen = post;
            yaw = startYaw;
            health = Full;
            deadFor = windup = -1;
            alerted = false;
            cooldown = AttackCooldown * (0.5f + quirk);
            strafeTimer = StrafeTime * quirk;
            body.dead = -1;
            body.gameObject.SetActive(true);
        }

        static MovementTuning Slowed()
        {
            if (tuning) return tuning;
            tuning = Instantiate(Kit.I.movement);
            tuning.walkSpeed = tuning.sprintSpeed = 280;
            tuning.groundAccel = tuning.groundFriction = 2500;
            tuning.jumpHeight = 60;
            tuning.airJumps = 0;
            tuning.dashCharges = 0;
            tuning.wallRunMinSpeed = float.PositiveInfinity;
            tuning.wallJumps = 0;
            tuning.maxSpeed = 1200;
            return tuning;
        }

        public override void Damage(float amount, Vector3 direction, bool violent)
        {
            if (!Alive) return;
            health -= amount;
            flash = 1;
            body.flinch = Mathf.Min(body.flinch + amount / 60, 1);
            alerted = true; // shooting one from behind still gets its attention
            Fx.I.Blood(Middle + Vector3.up * 8, direction, violent ? 26 : 9);
            if (health > 0) return;
            deadFor = 0;
            windup = -1;
            if (violent || amount >= GibDamage)
            {
                body.gameObject.SetActive(false);
                Fx.I.Gib(Feet, Movement.Flat(direction).normalized);
            }
            else
            {
                body.dead = 0;
                // Falls away from the shot.
                var away = Movement.Flat(direction);
                if (away.sqrMagnitude > 0.01f) yaw = Mathf.Atan2(-away.x, -away.z);
                Fx.I.Blood(Middle, direction, 34);
                Sfx.At("Splat", Middle, 0.8f);
            }
            Game.I.HunterDied();
        }

        public void Tick(float dt)
        {
            var player = Game.I.Player;
            if (!Alive)
            {
                deadFor += dt;
                body.dead = body.dead < 0 ? -1 : deadFor;
                // The body still falls to the ground.
                previous = state.position;
                state = Movement.Step(state, new MoveInput(), Slowed(), dt);
                if (respawns && deadFor >= RespawnTime) Stand();
                return;
            }

            var eye = state.position + Eye;
            var toPlayer = player.EyePosition - eye;
            var distance = toPlayer.magnitude;
            var sees = distance < SightRange && World.Clear(eye, player.EyePosition);
            if (sees)
            {
                alerted = true;
                lastSeen = player.State.position;
            }

            var wish = Vector2.zero;
            if (alerted)
            {
                var flat = Movement.Flat((sees ? player.State.position : lastSeen) - state.position);
                if (flat.magnitude > 1) yaw = Mathf.Atan2(flat.x, flat.z);
                strafeTimer -= dt;
                if (strafeTimer <= 0)
                {
                    strafe = -strafe;
                    strafeTimer = StrafeTime * (0.7f + 0.6f * quirk);
                }
                if (!sees) wish = flat.magnitude > 60 ? Vector2.up : Vector2.zero;
                else if (distance > KeepAway) wish = Vector2.up;
                else if (distance < TooClose) wish = Vector2.down;
                else wish = new Vector2(strafe, 0);
            }

            // Pushing forward but not getting anywhere: hop.
            var jump = false;
            if (wish.y > 0 && state.onGround && Movement.Flat(state.velocity).magnitude < 40)
            {
                stuck += dt;
                if (stuck > 0.4f)
                {
                    jump = true;
                    stuck = 0;
                }
            }
            else stuck = 0;

            previous = state.position;
            state = Movement.Step(state, new MoveInput { wish = wish, yaw = yaw, jump = jump }, Slowed(), dt);
            if (state.position.y < -2000)
            {
                state = MovementState.At(post);
                previous = post;
            }

            if (windup >= 0)
            {
                windup += dt;
                if (windup < Windup) return;
                windup = -1;
                cooldown = AttackCooldown * (0.8f + 0.4f * quirk);
                if (sees) Fire(player);
            }
            else if (sees)
            {
                cooldown -= dt;
                if (cooldown <= 0) windup = 0;
            }
        }

        void Fire(Player player)
        {
            var muzzle = state.position + Quaternion.Euler(0, yaw * Mathf.Rad2Deg, 0) * muzzleAt;
            var chest = player.State.position + Vector3.up * 36;
            var aim = chest + player.State.velocity * (Vector3.Distance(muzzle, chest) / Slug.Speed * Lead);
            Slug.Fire(muzzle, (aim - muzzle).normalized);
            body.kick = 1;
            Fx.I.Flash(muzzle, new Color(1, 0.6f, 0.25f), 420, 0.08f, 1.6f);
            Fx.I.Smoke(muzzle, 12);
            Sfx.At("Rifle", muzzle);
        }

        void Update()
        {
            var dt = Time.deltaTime;
            transform.position = Vector3.Lerp(previous, state.position, Game.Blend);
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.Euler(0, yaw * Mathf.Rad2Deg, 0), 1 - Mathf.Exp(-14 * dt));
            body.speed = Alive ? Movement.Flat(state.velocity).magnitude : 0;
            body.grounded = state.onGround || !Alive;
            var player = Game.I.Player;
            if (alerted && Alive)
            {
                var to = player.EyePosition - Vector3.up * 14 - (state.position + Eye);
                body.aim = Mathf.Lerp(body.aim, Mathf.Clamp(Mathf.Atan2(to.y, Movement.Flat(to).magnitude) * Mathf.Rad2Deg, -45, 50), 1 - Mathf.Exp(-10 * dt));
            }
            flash = Mathf.MoveTowards(flash, 0, dt * 12);
            body.kick = Mathf.MoveTowards(body.kick, 0, dt * 6);
            body.flinch = Mathf.MoveTowards(body.flinch, 0, dt * 4);
            var glow = windup >= 0 ? windup / Windup : 0;
            body.brace = Mathf.Lerp(body.brace, windup >= 0 ? 1 : 0, 1 - Mathf.Exp(-12 * dt));
            body.Flash(flash * 0.8f);
            muzzleGlow.SetColor("_EmissionColor", Color.Lerp(new Color(0.25f, 0.08f, 0.03f), new Color(9, 4, 1.2f), glow * glow));
            warning.enabled = glow > 0;
            warning.intensity = Fx.Bright(0.5f * glow);
        }
    }

    /// A hunter's glowing slug: slow enough to dodge. Dash and it goes straight through you.
    public class Slug : MonoBehaviour
    {
        public const float Speed = 1300, Damage = 15, Radius = 7;

        Vector3 velocity;
        float life = 4;
        Material look;

        public static void Fire(Vector3 from, Vector3 direction)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Quad);
            go.name = "Slug";
            Destroy(go.GetComponent<Collider>());
            var slug = go.AddComponent<Slug>();
            slug.velocity = direction * Speed;
            var r = go.GetComponent<Renderer>();
            r.material = Kit.I.slug;
            slug.look = r.material; // its own copy, where `a = b = c` would hand over the shared one
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            go.transform.position = from;
            go.transform.localScale = Vector3.one * Radius * 3;
            var light = go.AddComponent<Light>();
            light.color = new Color(1, 0.5f, 0.15f);
            light.range = 240;
            light.intensity = Fx.Bright(0.25f);
        }

        void FixedUpdate()
        {
            var dt = Time.fixedDeltaTime;
            var player = Game.I.Player;
            var travel = velocity * dt;
            var from = transform.position;
            // The player's body as a line from just above the feet to just below the crown.
            var low = player.State.position + Vector3.up * 16;
            var high = low + Vector3.up * 40;
            for (var t = 0.5f; t <= 1; t += 0.5f)
            {
                var at = from + travel * t;
                var along = Mathf.Clamp01(Vector3.Dot(at - low, high - low) / (high - low).sqrMagnitude);
                if (Vector3.Distance(at, Vector3.Lerp(low, high, along)) >= 16 + Radius || player.State.dash != null) continue;
                Game.I.HurtPlayer(Damage);
                Destroy(gameObject);
                return;
            }
            life -= dt;
            if (World.CastRay(from, travel, out var hit)) Fx.I.Dust(hit.point, hit.normal);
            else if (life > 0)
            {
                transform.position += travel;
                return;
            }
            Destroy(gameObject);
        }

        void LateUpdate()
        {
            transform.rotation = Game.I.Player.Eye.rotation;
            look.mainTextureOffset = new Vector2((int)(life * 20) % 4 * 0.25f, 0); // four flickering pictures in a strip
        }

        void OnDestroy() => Destroy(look);
    }
}
