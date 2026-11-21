@com.example.ModuleMarker
open module com.example.app {
    requires com.example.base;
    requires transitive com.example.api;
    requires static com.example.optional;
    exports com.example.api;
    exports com.example.exported to com.example.client, com.example.other;
    opens com.example.internal;
    opens com.example.opened to com.example.reflect;
    uses com.example.api.Service;
    provides com.example.api.Service with com.example.internal.FirstImpl, com.example.internal.SecondImpl;
}
