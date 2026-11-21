()
(greet name)
(clojure.core/inc 1)
(^:private secret)

[]
[1 2 3]
[1, 2, 3]

{}
{:name "greet" :ns user/name}

#{}
#{1 2 3}
#{:a, :b}

{:pairs [[:a 1] [:b 2]]
 :inner {:k #{:x :y}}
 :empty []}

(foo
  ; comment inside a list
  #_ skipped
  bar)

[1 #_ 2 3]
