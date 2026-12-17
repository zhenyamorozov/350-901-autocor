Protocol stack:
* Transport: usually SSH port 830
* Encoding: strictly XML
* Session: stateful (open session, do work, close session)

Multiple configurations:
* `running`
* `startup`
* `candidate`

NETCONF Operations
* `<get>` - retrieve **running-config** or **operational state**
* `<get-config>` - retrieve from a specified datastore (running, startup, candidate)
* `<edit-config>` - modify part of configuration (Create, Update, Delete)
* `<copy-config>` - create or replace entire configuration
* `<delete-config> `- delete entire configuration (running cannot be deleted)
* `<lock>`, `<unlock>`
* `<close-session>`    