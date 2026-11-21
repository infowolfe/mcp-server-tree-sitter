module Corpus.Quotes where

e = [e| x + y |]
t = [t| Int |]
p = [p| Just x |]
d = [d| data A = A |]
emptyQ = [| x |]
typed = [|| x ||]
typedE = [e|| x ||]
qq = [quoter| body text |]
spl = $name
spl2 = $$name
splPar = $(name)
qname = 'name
qty = ''Box

$topName
