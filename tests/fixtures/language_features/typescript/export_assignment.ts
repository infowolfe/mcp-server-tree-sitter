// export = cannot share a file with other export forms.
import req = require('cjs');
import Alias = req.Nested;
export = Alias;
