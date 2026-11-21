[@@@floating "note"]
[@@@typed: int -> int]
[@@@signed: sig end]
[@@@matched? Some value when true]

[%%item 1]
[%%typed: string]
{%%quoted|payload %d@[|}
{%%quoted|payload|}[@@after]
{%%ext foo|hello %d@[|foo}

let [@inline] marker = 1 [@@ocaml.doc "marker"]
let%local renamed = [@punch] marker

let extended = [%show 1]
let typed_ext = [%show: int]
let quoted_ext = {%show|hello %d@[|}
