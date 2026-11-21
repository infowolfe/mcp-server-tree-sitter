# Classes, modules, and the parameter forms that can only appear on methods.

module Box
  class Box::Inner < Object
    @@count = 0

    def initialize(name)
      @name = name
      @@count += 1
    end

    def greet(name)
      super
      super(name)
      yield name
      return name
    end

    def optional(name = 1)
      name
    end

    def keywords(name:, other: 1)
      name
    end

    def splatted(*name, **kwargs, &blk)
      name
    end

    def strict(**nil)
      nil
    end

    def forwarded(...)
      other(...)
    end

    def destructured((name, other))
      name
    end

    def anonymous(*, **, &)
      nil
    end

    def +(other)
      other
    end

    def [](index)
      index
    end

    def name=(value)
      @name = value
    end

    def self.wave(name)
      name
    end

    class << self
      def shout(name)
        name
      end
    end

    alias hello greet
    alias :wave_alias :greet
    undef to_s
    alias + plus
  end
end

target = Object.new

def (target).greet(name)
  name
end

def label(name) = name
