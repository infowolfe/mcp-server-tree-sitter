extern alias LibraryAlias;

global using System;
global using static System.Console;
global using IntAlias = System.Int32;

using LibraryAlias::System.Collections.Generic;
using System.Collections.Generic;

[assembly: Marker("assembly marker")]
[module: Marker("module marker")]

[System.AttributeUsage(System.AttributeTargets.All, AllowMultiple = true)]
public sealed class MarkerAttribute : System.Attribute
{
    public MarkerAttribute()
    {
    }

    public MarkerAttribute(string message)
    {
    }
}

namespace Feature.Declarations
{
    using Inner = System.Int32;

    [type: System.Obsolete]
    public abstract partial class Sample<TIn, TOut> : List<TIn>, IList<TIn>, IDisposable
        where TIn : class, new()
        where TOut : struct, System.IDisposable
    {
        public new const int Count = 1;

        [field: System.Obsolete]
        public readonly int Seed;
        public volatile int Flag;
        public required string Label;

        [event: System.Obsolete]
        public event System.EventHandler? Clicked;
        public event System.EventHandler Custom
        {
            add { }
            remove { }
        }

        [property: System.Obsolete]
        public int Value
        {
            get => Seed;
            set => Flag = value;
        }

        public int Initialized
        {
            get => Seed;
            init { }
        }

        public int Arrow => Count;

        public new int this[int index]
        {
            get => index;
            set { }
        }

        public string this[string key] => key;

        public int this[params int[] indexes] => indexes.Length;

        public Sample(int seed) : base()
        {
            Seed = seed;
        }

        public Sample(string label) : this(label.Length)
        {
            Label = label;
        }

        static Sample()
        {
        }

        ~Sample()
        {
        }

        [return: Marker]
        [method: System.Obsolete]
        public TOut Convert<TExtra>([param: Marker] TIn value, TExtra extra)
            where TExtra : class
        {
            return default;
        }

        public void Dispose()
        {
        }

        void IDisposable.Dispose()
        {
        }

        TIn IList<TIn>.this[int index]
        {
            get => default;
            set { }
        }

        public static Sample<TIn, TOut> operator +(Sample<TIn, TOut> left, Sample<TIn, TOut> right) => left;

        public static Sample<TIn, TOut> operator -(Sample<TIn, TOut> left, Sample<TIn, TOut> right) => right;

        public static implicit operator int(Sample<TIn, TOut> value) => value.Seed;

        public static explicit operator string(Sample<TIn, TOut> value) => value.Label;

        public class Nested
        {
            public int Id;
        }
    }

    public class ParentClass(int value)
    {
        public int Value { get; } = value;
    }

    public class ChildClass(int value) : ParentClass(value), IDisposable
    {
        public void Dispose()
        {
        }
    }

    public record ParentRecord(int Value);

    public record ChildRecord(int Value) : ParentRecord(Value);

    public record class NamedRecord(string Name);

    public record struct PointRecord(int X, int Y);

    public readonly ref struct Buffer<T> where T : unmanaged
    {
        public readonly int Length;
    }

    public interface IBox<in T, out TResult> : System.IDisposable
        where T : class
    {
        TResult Read(T value);
    }

    public delegate TResult Mapper<[typevar: Marker] in T, out TResult>(T value)
        where TResult : class;

    [System.Flags]
    public enum Color : int
    {
        [System.Obsolete]
        Red = 1,
        Green = 2,
        Blue = Red | Green,
    }

    file class HiddenFileLocal
    {
        public int Marker;
    }

    public static class TextExtensions
    {
        extension(string text)
        {
            public int Measure() => text.Length;

            public int Size => text.Length;

            public static string operator +(string left, string right) => left;
        }

        extension<T>(IList<T> source)
            where T : class
        {
            public T? FirstOrMissing() => source.Count == 0 ? default : source[0];
        }

    }
}
