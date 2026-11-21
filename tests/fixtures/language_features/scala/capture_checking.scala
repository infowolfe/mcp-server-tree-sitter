package demo.capture

class Reader uses Console.io, Partition.this.underlying {
  def next: Int = 1
}

trait Store {
  update def put(value: Int): Unit

  def drop(consume resource: Resource): Unit = ()
}

object CaptureOps {
  def add(future: Future[Item]^{futures*}): Unit = ()

  def pure(value: Int -> String): String = value(1)

  type Reach = () ->{procs*} Unit
}
