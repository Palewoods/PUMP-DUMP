using UnityEngine;

namespace PumpDump
{
    /// Something to be read: where it is, what it says, and what you know once you have.
    public class Clue
    {
        public Vector3 at;
        public string title, words, tells;
    }

    /// What you're in a place for, where that isn't to get to the far end of it. How far you've got is kept with what you've
    /// picked up, by place.
    public abstract class Errand : MonoBehaviour
    {
        /// How near you have to be to read something, and how squarely you have to look at it.
        const float Near = 125, Squarely = 26;

        /// How near you have to get to a checkpoint.
        public virtual float Beside => 250;
        /// What's in front of you, if it can be read.
        public Clue Reading { get; private set; }
        /// When what you're after last changed.
        public float ToldAt { get; protected set; }
        /// It's done, and there's only getting out.
        public abstract bool Out { get; }
        public abstract string Done { get; }
        /// What you're doing, and what you've got to go on.
        public abstract (string what, string how) Aim { get; }
        /// Where your heart wants to be.
        public abstract Vector3? Goal { get; }
        protected abstract Clue[] Clues { get; }
        /// Where your eyes are, once getting out of here has got hold of you.
        public (Vector3 at, Quaternion turn)? Eyes { get; protected set; }
        /// You're at the way out: whether you've gone. There may be something to see first.
        public virtual bool Left() => true;
        /// Somebody big, or something slow: what it's called and how much of it there is, for the top of the screen.
        public virtual (string name, float share)? Bar => null;
        /// How far the music and the air are out of the way, 0..1.
        public virtual float Hush => 0;
        /// Anything to draw over what you see while something's got hold of your eyes.
        public virtual void Draw() { }
        /// For looking at it from some way in.
        public abstract void Skip(int to);

        Clue held;
        float until;

        protected static bool Known(Clue clue) => Game.I.Taken.Contains(clue.at);

        /// In front of you whether you look at it or not.
        protected void Hold(Clue clue, float seconds) => (held, until) = (clue, Game.I.Clock + seconds);

        /// Stood in front of it and looking at it: that's reading.
        public virtual void Tick(float dt)
        {
            var game = Game.I;
            Reading = game.Clock < until ? held : null;
            if (Reading != null) return;
            var eye = game.Player.Eye;
            var best = Squarely;
            foreach (var clue in Clues)
            {
                var to = clue.at - eye.position;
                if (to.magnitude > Near || Vector3.Angle(eye.forward, to) is var off && off > best) continue;
                (Reading, best) = (clue, off);
            }
            if (Reading == null || Known(Reading)) return;
            game.Taken.Add(Reading.at);
            if (Reading.tells == null) return;
            ToldAt = game.Clock;
            Sfx.Play("Chime");
        }
    }
}
