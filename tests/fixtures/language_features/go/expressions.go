package corpus

import (
	"fmt"
	"strings"
)

func Both[T, U any](left T, right U) (T, U) {
	return left, right
}

func Clone[T any](value T) T {
	return value
}

type Pair[T, U any] struct {
	Left  T
	Right U
}

// Instantiating with two arguments cannot be an index, and it is legal Go.
var instantiated = Both[int, string]

var sliceIdentity = Clone[[]byte]

func expressions(ch chan int, xs []int, v any) {
	total := (1 + 2) * 3
	_ = total / 2
	_ = total % 2
	_ = +1
	_ = -1
	_ = !true
	_ = ^1
	pointer := &total
	_ = *pointer
	_ = <-ch
	_ = xs[0]
	_ = xs[1:2]
	_ = xs[1:2:3]
	_ = v.(int)
	_ = v.(interface{ Close() })
	_ = []byte("hi\n")
	_ = map[string]int(nil)
	_ = (chan int)(nil)
	_ = [...]int{1, 2}
	_ = [2]int{0: 1, 1: 2}
	_ = []int{1, 2}
	_ = []int{0: 1}
	_ = [][]int{{1}}
	_ = map[string]int{"a": 1}
	_ = struct{ Name int }{1}
	_ = struct{ Name int }{Name: 1}
	_ = Pair[int, string]{Left: 1, Right: "b"}
	_ = strings.Builder{}
	add := func(left, right int) int { return left + right }
	_ = add(1, 2)
	show(xs...)
	_ = make([]int, 0, 4)
	_ = new(int)
	_ = 1i
	_ = 1.5
	_ = 'a'
	_ = `raw`
	_ = true
	_ = false
	var absent any = nil
	_ = absent
	_ = 1 == 2
	_ = 1 != 2
	_ = 1 < 2
	_ = true && false
	_ = true || false
	_ = 1 << 2
	_ = fmt.Sprintf("%d", total)
	left, right := instantiated(1, "b")
	_ = left
	_ = right
}

func show(items ...int) {
	show(items...)
}
