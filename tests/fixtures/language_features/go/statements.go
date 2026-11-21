package corpus

import "fmt"

// control keeps every statement inside a function body. A label at the end of
// a block is accepted by the Go parser and is not a top-level statement.
func control(ch chan int, xs []int, v any) {
	;
	fmt.Println(xs)
	ch <- 1
	xs[0]++
	xs[0]--
	xs[0] = 1
	xs[0] += 2
	left, right := 1, 2
	_ = left + right
Outer:
	for i := 0; i < len(xs); i++ {
		if i == 0 {
			continue Outer
		}
		break Outer
	}
	for {
		break
	}
	for len(xs) > 0 {
		break
	}
	for k, val := range xs {
		_ = k
		_ = val
	}
	for range xs {
	}
	if init := 1; init > 0 {
	} else if false {
	} else {
	}
	switch init := 1; init {
	case 1, 2:
		fallthrough
	default:
	}
	switch init := 1; y := v.(type) {
	case int, *int:
		_ = init
		_ = y
	default:
	}
	var got int
	select {
	case value := <-ch:
		_ = value
	case got = <-ch:
		_ = got
	case <-ch:
	case ch <- 1:
	default:
	}
	go fmt.Println(1)
	defer fmt.Println(2)
	goto Start
Start:
	goto End
End:
	return
}

func answer() int {
	return 1
}

func trailing() {
	goto Trailing
Trailing:
}
