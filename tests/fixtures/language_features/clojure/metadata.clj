^:private secret
^{:doc "returns name"} greet
^String name
^:private
secret

#^:old legacy
#^{:private true} hidden
#^:old
legacy

^:a #^:b both

^{:private true} (greet name)
^:m [1 2]
^:m {:a 1}
^:m #{1}

#_ discarded
#_(greet name)
#_
; discarded after a comment
discarded

#^:old #_ extra kept
