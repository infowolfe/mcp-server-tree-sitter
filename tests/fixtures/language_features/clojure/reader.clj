#(identity %)
#(%)
^:fn #(inc %)

#"a+"
#"\d+"
#"\""

#?(:clj greet :cljs js-greet)
#?
(:default 1)
^:cond #?(:clj 1)

#?@(:clj [1 2] :cljs [3])
[^:x #?@(:clj [[:a]] :cljr [[:b]])]

#::{}
#::{:a 1}
#:user{:name "greet"}
#:user/alias{:x 1}
#:prefix{:a 1 :b 2}
^{:doc "ns map"} #::{:a 1}
#:outer{:first "name"
        :area #:inner{:name "nested"}}

#'secret
#'clojure.core/inc
^:var #'secret

##Inf
##-Inf
##NaN
## Inf
###=(identity NaN)

#=(vector 1 2)
#=java.lang.String
^:x #=(vector 1)
#= ^:a java.lang.String
#=#?(:clj (identity 1))

#uuid "00000000-0000-0000-0000-000000000000"
#inst "2020-01-01T00:00:00.000-00:00"
#user.Point [1 2]
#user.Point{:x 1 :y 2}
^:tagged #uuid "00000000-0000-0000-0000-000000000000"
# ^:a uuid "00000000-0000-0000-0000-000000000000"
# #_ 1 uuid "tagged-after-discard"

@holder
@(atom 1)
^:d @holder

'quoted
'(greet name)
':kw
^:q 'quoted

`(greet ~name ~@[1 2 3])
^:sq `quoted
``nested
~outside
~@outside-splice
