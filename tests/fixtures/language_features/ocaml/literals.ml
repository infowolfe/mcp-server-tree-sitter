#!/usr/bin/env ocaml
# 1 "literals.ml"
#use "helpers.ml"
#load {|dynlink.cma|}
#print_depth 12
#install_printer marker
#trace Stdlib
#verbose true
(* nested (* comment *) with a char 'c' and "quotes" *)

let marker = 1;;
marker;;
1 + 2;;
;;
