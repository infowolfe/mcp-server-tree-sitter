sealed class Shape<@NonNull T extends Number & Comparable<T>>
        extends java.util.ArrayList<@NonNull T>
        implements Runnable, java.io.Serializable
        permits Circle, OpenShape {

    private static final int[] EMPTY = new int[] {0};

    private final T value;

    java.util.@NonNull Map.Entry entry;

    java.util.List<? extends Number> upper;

    java.util.List<? super @NonNull Integer> lower;

    java.util.List<?> unbounded;

    static {
        int ready = 1;
    }

    public Shape() {
        super();
    }

    public <U> Shape(T value, U extra) {
        this();
        this.value = value;
    }

    @Override
    public void run() {
    }

    public void copy(Shape<T> this, final int xs[], String... parts)
            throws Exception, java.io.IOException {
    }

    public int legacy()[] {
        return null;
    }
}

final class Circle extends Shape<Integer> {
    public Circle() {
        super();
    }
}

non-sealed class OpenShape extends Shape<Integer> {
    public OpenShape() {
        super();
    }
}

sealed interface Printable extends Runnable, java.io.Serializable permits Document {
    int LIMIT = 1;

    int[] FLAGS = {1, 2};

    void print();

    default int size() {
        return LIMIT;
    }
}

final class Document implements Printable {
    @Override
    public void print() {
    }
}

record Named<T extends Number>(T value) implements Runnable {
    public Named {
    }

    @Override
    public void run() {
    }
}

enum Color implements Runnable {
    RED(1) {
        @Override
        public void run() {
        }
    },
    BLUE(2);

    private final int code;

    Color(int code) {
        this.code = code;
    }

    @Override
    public void run() {
    }
}

@interface Info {
    String value() default "x";

    int[] nums() default {1, 2};

    Class<?> type() default Object.class;

    Info nested() default @Info;

    int grid()[] default {0};
}

@interface Marker {
}

@Info("x")
@Info(value = "y", nums = {1, 2})
@Marker
class Annotated {
}

class SuperBox<T> {
    public <U> SuperBox(U extra) {
    }
}

class SubBox extends SuperBox<String> {
    public SubBox() {
        <Integer>super(1);
    }

    public SubBox(int ignored) {
        this();
    }
}

class Enclosing {
    class InnerSuper {
        public <T> InnerSuper(T value) {
        }
    }
}

class InnerChild extends Enclosing.InnerSuper {
    InnerChild(Enclosing enclosing) {
        enclosing.<String>super("name");
    }
}

@interface NonNull {
}
