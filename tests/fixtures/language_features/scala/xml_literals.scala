object Markup {
  def render(name: String, flag: Boolean): Any = {
    val simple = <book>hi</book>
    val empty = <note/>
    val attributed = <link href="https://example.com" rank='1'/>
    val bracedAttr = <elem key={name}/>
    val prefixed = <z:hello xmlns:z="urn:demo">text</z:hello>
    val embedded = <title>{name}</title>
    val mixed =
      <library>
        <book><title>{name}</title></book>
        {{escaped}}
      </library>
    val comment = <!-- catalog comment -->.toString
    val instruction = <?target version="1"?>.toString
    val data = <![CDATA[ "quoted" ]]>.toString
    val nested = <root><!-- inner --><![CDATA[x]]><?target q?></root>
    val sequence = <a/><b/>
    val compared = if (flag) name.length else 0
    name match {
      case <hello/> => true
      case <ns:item/> => true
      case <title>{_*}</title> => false
      case <book>{rest @ _*}</book> => rest
      case <library><book/>{rest @ _*}</library> => rest
      case _ => false
    }
  }
}
