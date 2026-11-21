// Declarations cover package, import, const, var, and type forms.
package corpus

import "fmt"

import (
	. "io"
	_ "os"
	alias "strings"
)

// A line comment is a comment node, as is the block below.
const interpreted = "hello\n"

/*
A block comment still belongs to the source file.
*/
const raw = `raw
text`

const typed int = 1

const (
	zero           = iota
	one
	runeValue      = 'a'
	floatValue     = 1.5
	imaginaryValue = 1i
	yes            = true
	no             = false
)

var single int = 1

var (
	alpha   int = 1
	beta        = 2
	gamma   int
	nothing *int = nil
)

type Plain = int

type List[T any] = []T

type Slot[T any] struct {
	Item T
}

type Box[T any] struct {
	Name, Extra int `json:"name"`
	inner
	*hook
	fmt.Stringer
	Slot[int]
	builder alias.Builder
}

type inner struct{}

type hook struct{}

type Set interface {
	~int | ~[]byte
	error
	Read([]byte) (int, error)
	Reader
}

type sendChan chan<- int

type recvChan <-chan int

type bothChan chan int

type handler func(int, ...string) (int, error)

type array [3]int

func Identity[T any](value T) T {
	return value
}

func Constrained[T ~int | string](value T) T {
	return value
}

func (box *Box[T]) Value(fallback T) T {
	return fallback
}

func spread(head int, rest ...string) {}

func wrapped(value (int)) (int) {
	return value
}

// Reader comes from the dot import. The blank name is an ordinary identifier.
var _ Reader
