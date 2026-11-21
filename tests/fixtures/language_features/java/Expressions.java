// Line comment covering the line_comment node.
class ExpressionBase {
    int value;
}

class GenericCtor {
    <T> GenericCtor(T value) {
    }
}

class Expressions extends ExpressionBase {
    /* Block comment covering the block_comment node. */

    byte small = 1;

    short mid = 1;

    int dec = 1_000;

    int hex = 0xFF;

    int oct = 01;

    int bin = 0b1010_0101;

    long big = 1L;

    float width = 1.0f;

    double sci = 1e-2;

    double dot = .5;

    double height = 0x1.0p1;

    double fraction = 0x.1p-1f;

    char letter = 'a';

    char newline = '\n';

    char slash = '\\';

    char quote = '\'';

    boolean ready = true;

    boolean disabled = false;

    Object empty = null;

    String mixed = "hello\n\u0041\\";

    String message = """
            hello
            world
            """;

    String escapedBlock = """
            line\nnext
            """;

    int[] row = new int[1];

    int[][] grid = new int[1][];

    int[] literal = new int[] {1, 2,};

    Class<?> stringClass = String.class;

    Class<?> intClass = int.class;

    Class<?> voidClass = void.class;

    Class<?> arrayClass = int[].class;

    Object identity = value -> value;

    Object either = (left, right) -> left;

    Object typed = (int value) -> value;

    Object none = () -> 1;

    Object blocked = (int value) -> {
        return value;
    };

    Object methodRef = String::length;

    Object superRef = super::hashCode;

    Object selfRef = this::<String>copy;

    Object arrayRef = int[]::new;

    Object genericRef = java.util.ArrayList<String>::new;

    Object constructorRef = Expressions::new;

    Object constructed = new <String>GenericCtor("name");

    Object anonymous = new Object() {
        int created;
    };

    int value;

    class Inner extends Expressions {
        int qualified = Expressions.this.value;

        int inherited = super.value;

        int outerSuper = Expressions.super.value;

        void invoke() {
            Expressions.super.hashCode();
        }
    }

    void expressions(Object item, boolean flag, int[] items, String[] names) {
        int wrapped = (dec);
        int computed = +dec + -dec + ~dec;
        boolean inverted = !flag;
        boolean compared = dec == dec && dec != hex || dec < hex && dec > hex && dec <= hex && dec >= hex;
        int bits = dec & hex | bin ^ dec << 1 >> 1 >>> 1 * dec / 1 % 2 - oct;
        int picked = flag ? dec : hex;
        dec = 1;
        dec += 1;
        dec -= 1;
        dec *= 1;
        dec /= 1;
        dec %= 1;
        dec &= 1;
        dec |= 1;
        dec ^= 1;
        dec <<= 1;
        dec >>= 1;
        dec >>>= 1;
        dec++;
        ++dec;
        dec--;
        --dec;
        row[0] = dec;
        row[0]++;
        this.value = dec;
        int cell = row[0];
        int narrowed = (int) item;
        Object intersection = (Runnable & java.io.Serializable) item;
        Object annotated = (@NonNull String) item;
        boolean named = item instanceof final String text;
        boolean typedPattern = item instanceof String;
        boolean recordPattern = item instanceof Point(int x, int y);
        boolean nestedPattern = item instanceof Pair(Point(int x, int y), String label);
        copy();
        this.<String>copy();
        super.hashCode();
        names.clone();
        Object born = new Expressions().new Inner();
    }

    void statements(Object item, boolean flag, int code, String[] names, java.io.Closeable passed) {
        final int start = 0, slots[] = {1};
        int index = 0;
        int _ = 1;
        if (flag) {
            return;
        } else {
            int unused = 0;
        }
        while (flag) {
            break;
        }
        loop:
        while (flag) {
            if (flag) {
                break loop;
            }
            continue loop;
        }
        do {
            continue;
        } while (flag);
        for (int i = 0, columns[] = {1}; i < 1; i++, columns[0]++) {
        }
        for (index = 0; index < 1; index++) {
        }
        for (final String name : names) {
            int length = name.length();
        }
        for (String _ : names) {
        }
        switch (code) {
            case 1, 2:
                break;
            default:
                break;
        }
        int matched = switch (item) {
            case String text when text != null -> text.length();
            case Pair(Point(int x, int y), String label) -> x;
            case Point(int x, _) -> x;
            case null -> 0;
            default -> 0;
        };
        int yielded = switch (code) {
            case 1 -> {
                yield 1;
            }
            default -> {
                yield matched;
            }
        };
        switch (code) {
            case 0 -> throw new IllegalStateException();
            default -> {
            }
        }
        assert flag;
        assert flag : "not ready";
        synchronized (this) {
            int held = 1;
        }
        try {
            throw new java.io.IOException();
        } catch (final java.io.IOException | Error caught) {
            return;
        } finally {
            int done = 1;
        }
        try (java.io.Closeable opened = null; passed; this.passed) {
            int used = 1;
        } catch (Exception _) {
        } finally {
            int closed = 1;
        }
        label:
        if (yielded > 0) {
            int seen = matched;
        }
    }

    java.io.Closeable passed;

    <T> void copy() {
    }
}
