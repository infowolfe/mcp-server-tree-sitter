const element = (
  <section
    id="main"
    title={"title"}
    data-flag={flag}
    svg:role="img"
    {...props}
  >
    hello &amp; world &#65; &#x1F; &nbsp;
    <span>nested</span>
    {value}
    {`text`}
    {...children}
    {/* note */}
  </section>
);

const closed = <img src="a &amp; b" alt="quote" />;
const namespaced = <svg:path d="m" />;
const namedPair = <a:b>text</a:b>;
const member = <Menu.Item />;
const typedMember = <Menu.Item<string> />;
const typed = <Widget<string> value={1}>child</Widget>;
const fragment = (
  <>
    <span>a</span>
    text
  </>
);
const empty = <></>;
