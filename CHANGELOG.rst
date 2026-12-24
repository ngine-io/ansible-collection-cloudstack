==========================================
Apache CloudStack Collection Release Notes
==========================================

.. contents:: Topics

v3.3.2
======

Security Fixes
--------------

- inventory - Instances named like a group defined in ``groups`` are now always skipped with a warning. Previously, such an instance could be targeted instead of the group if no instance matched the group, or cause parsing to fail, resulting in an empty inventory.

v3.3.1
======

Breaking Changes / Porting Guide
--------------------------------

- inventory - As a consequence of the security fix, ``ansible-inventory --list`` also returns string values as ``{"__ansible_unsafe":"..."}`` with ansible-core 2.18 and older, as it already does with ansible-core 2.19 and newer. Playbooks are not affected.
- inventory - As a consequence of the security fix, all instances sharing the same name are now skipped with a warning. Previously, the last one returned by the API silently replaced the others. Rename the instances or use the filter options to get unique names.
- inventory - As a consequence of the security fix, instance tag keys and values are always strings. Previously, values such as ``true`` or ``1`` were converted to booleans or numbers. Use filters such as ``tags.mytag | bool`` or ``tags.mytag | int`` in ``groups``, ``compose`` and ``keyed_groups`` where needed.
- inventory - As a consequence of the security fix, no instances are added to the inventory if parsing fails, e.g. with ``strict`` enabled. Previously, the instances processed before the error were kept.

Security Fixes
--------------

- inventory - Fixed injection of arbitrary host variables, which allowed CloudStack users able to modify an instance (e.g. its group or tags) to execute commands on the Ansible control node. Values returned by the API are no longer rendered to and parsed from YAML, and are no longer evaluated as templates. Reported by Ben Racz, fusiongate.com (@beracz).
- inventory - Instances named like an existing inventory group (e.g. ``all``) or ``localhost`` are now skipped with a warning. Previously, they allowed CloudStack users to set variables of other hosts, e.g. ``ansible_host``.

v3.3.0
======

New Modules
-----------

- internal_lb_vm - Manages internal load balancer instances on Apache CloudStack based clouds.
- lb_internal - Manages internal load balancers on Apache CloudStack based clouds.
- lb_internal_member - Manages internal load balancer members on Apache CloudStack based clouds.

v3.2.0
======

Bugfixes
--------

- The removed routing to module names with ``cs_`` prefix instroduced in 3.1.0 has been restored. Backwards compatibility with existing playbooks is now ensured.

New Modules
-----------

- ssl_cert - Manages SSL certificates on Apache CloudStack based clouds.

v3.1.0
======

Minor Changes
-------------

- firewall - Implemented support for ``dest_cidrs`` (https://github.com/ngine-io/ansible-collection-cloudstack/issues/76).
- instance - Added a new argument ``match_display_name`` to control whether to find instances by display name (https://github.com/ngine-io/ansible-collection-cloudstack/pull/164).
- instance - Improved return values related to user data (https://github.com/ngine-io/ansible-collection-cloudstack/pull/168).
- instance - Optimized API query with keyword filtering resulting in reduced time consumption in larger environments (https://github.com/ngine-io/ansible-collection-cloudstack/pull/164).
- inventory - Added option to use public ip as hostname (https://github.com/ngine-io/ansible-collection-cloudstack/pull/116).
- inventory - Extended projects filter to allow project=-1, added project to returns (https://github.com/ngine-io/ansible-collection-cloudstack/pull/176).
- network - Extended returns with ``public_ips`` and ``snat_ip`` (https://github.com/ngine-io/ansible-collection-cloudstack/issues/121).
- role_permissions - Removed version check for EOL CloudStack version (https://github.com/ngine-io/ansible-collection-cloudstack/pull/168).

Removed Features (previously deprecated)
----------------------------------------

- The deprecated routing to module names with ``cs_`` prefix has been removed. Use the new module names instead.

Bugfixes
--------

- portforward - Fixed rule creation for primary IP of default NIC (https://github.com/ngine-io/ansible-collection-cloudstack/issues/108)

New Modules
-----------

- api_request - Executes ad\-hoc Apache CloudStack API requests.
- cluster_info - Gathering information about clusters from Apache CloudStack based clouds.
- pod_info - Gathering information about pods from Apache CloudStack based clouds.
- user_data - Manages user data on Apache CloudStack based clouds.
- vpc_private_gateway - Manages private gateways for VPCs on Apache CloudStack based clouds.
- vpn_user - Manages VPN users on Apache CloudStack based clouds.

v3.0.0
======

Major Changes
-------------

- Ensuring backwards compatibility and integration tests with CloudStack 4.17 and 4.18.
- General overhaul (black code style) and renaming of all modules (dropping ``cs_`` prefix) (https://github.com/ngine-io/ansible-collection-cloudstack/pull/141).
- Update cs dependency to >=3.4.0.

Bugfixes
--------

- Ensure tags are applied when creating or updating a template (https://github.com/ngine-io/ansible-collection-cloudstack/pull/154).

New Modules
-----------

- configuration_info - Gathering information about configurations from Apache CloudStack based clouds.

v2.5.0
======

Minor Changes
-------------

- cs_instance - Added new arguments ``user_data_name`` and ``user_data_details`` (https://github.com/ngine-io/ansible-collection-cloudstack/pull/134).
- cs_service_offering - Add support for storagetag (https://github.com/ngine-io/ansible-collection-cloudstack/pull/118).

v2.4.1
======

Bugfixes
--------

- Fixed a bug related to the new option ``validate_certs`` (https://github.com/ngine-io/ansible-collection-cloudstack/pull/135).

v2.4.0
======

Minor Changes
-------------

- Added possiblity to disable certs validation using ``validate_certs`` argument (https://github.com/ngine-io/ansible-collection-cloudstack/pull/131).
- cs_project - Extended to pass ``cleanup=true`` to the deleteProject API when deleting a project (https://github.com/ngine-io/ansible-collection-cloudstack/pull/122).

v2.3.0
======

Minor Changes
-------------

- cs_instance - The arguments ``cpu``, ``cpu_speed`` and ``memory`` are no longer required to be set together (https://github.com/ngine-io/ansible-collection-cloudstack/issues/111).
- cs_instance - The optional arguments ``pod`` and ``cluster`` has been added.

v2.2.4
======

Minor Changes
-------------

- Various documentation fixes and code improvements to address ansible sanity tests failure.

v2.2.3
======

Bugfixes
--------

- cs_instance - Fixed regression project ID KeyError if no project is used (https://github.com/ngine-io/ansible-collection-cloudstack/pull/94).

v2.2.2
======

Bugfixes
--------

- cs_instance - Fixed missing project ID to volume query when checking root disk size. (https://github.com/ngine-io/ansible-collection-cloudstack/pull/90).

v2.2.1
======

Bugfixes
--------

- cs_instance - Fixed attribute error in custom service offerings handling (https://github.com/ngine-io/ansible-collection-cloudstack/pull/87).

v2.2.0
======

Minor Changes
-------------

- cs_instance - add support for MAC address and IPv6 in ``ip_to_networks`` (https://github.com/ngine-io/ansible-collection-cloudstack/issues/78).
- cs_instance_info - implemented support for ``host`` filter (https://github.com/ngine-io/ansible-collection-cloudstack/pull/83).
- cs_network_offering - implemented support for ``tags``, ``zones`` and ``domains`` (https://github.com/ngine-io/ansible-collection-cloudstack/pull/82).

Bugfixes
--------

- cs_instance - Fixed custom service offerings usage (https://github.com/ngine-io/ansible-collection-cloudstack/issues/79).

v2.1.0
======

Minor Changes
-------------

- cs_physical_network - Added VXLAN as an option of isolation methods (https://github.com/ngine-io/ansible-collection-cloudstack/pull/73).
- instance - New style inventory plugin implemented for instances (https://github.com/ngine-io/ansible-collection-cloudstack/pull/66)

New Plugins
-----------

Inventory
~~~~~~~~~

- instance - Apache CloudStack instance inventory source

v2.0.0
======

Breaking Changes / Porting Guide
--------------------------------

- Authentication option using INI files e.g. ``cloudstack.ini`` has been removed. The only supported option to authenticate is by using the module params with fallback to the ENV variables.
- default zone deprecation - The `zone` param default value, across multiple modules, has been deprecated due to unreliable API (https://github.com/ngine-io/ansible-collection-cloudstack/pull/62).

v1.2.0
======

Minor Changes
-------------

- cs_instance - Fixed an edge case caused by `displaytext` not available (https://github.com/ngine-io/ansible-collection-cloudstack/pull/49).
- cs_network - Fixed constraints when creating networks. The param `gateway` is no longer required if the param `netmask` is given (https://github.com/ngine-io/ansible-collection-cloudstack/pull/54).

v1.1.0
======

Minor Changes
-------------

- Deprecated the funtionality of first returned zone to be the default zone because of an unreliable API. Zone will be required beginning with next major version 2.0.0.
- cs_ip_address - allow to pick a particular IP address for a network, available since CloudStack v4.13 (https://github.com/ngine-io/ansible-collection-cloudstack/issues/30).

v1.0.1
======

Minor Changes
-------------

- cs_configuration - Workaround for empty global settings idempotency (https://github.com/ngine-io/ansible-collection-cloudstack/pull/25).

v1.0.0
======

Minor Changes
-------------

- cs_vlan_ip_range - Added support to set IP range for system VMs (https://github.com/ngine-io/ansible-collection-cloudstack/pull/18)
- cs_vlan_ip_range - Added support to specify pod name (https://github.com/ngine-io/ansible-collection-cloudstack/pull/20)

v0.3.0
======

Minor Changes
-------------

- Added support for SSL CA cert verification (https://github.com/ngine-io/ansible-collection-cloudstack/pull/3)
