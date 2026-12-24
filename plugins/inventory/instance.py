# -*- coding: utf-8 -*-
#
# Copyright (c) 2020, Rafael del valle <rafael@privaz.io>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = """
name: instance
short_description: Apache CloudStack instance inventory source
author: Rafael del Valle (@rvalle)
version_added: 2.1.0
description:
  - Get inventory hosts from Apache CloudStack
  - Allows filtering and grouping inventory hosts.
  - |
      Uses an YAML configuration file ending with either I(cloudstack-instances.yml) or I(cloudstack-instances.yaml)
      to set parameter values (also see examples).
options:
  plugin:
    description: Token that ensures this is a source file for the 'instance' plugin.
    type: string
    required: True
    choices: [ ngine_io.cloudstack.instance ]
  hostname:
    description: |
        Field to match the hostname. Note v4_main_ip corresponds to the primary ipv4address of the first nic
        adapter of the instance.
    type: string
    default: v4_default_ip
    choices:
        - v4_default_ip
        - v4_public_ip
        - hostname
  filter_by_zone:
    description: Only return instances in the provided zone.
    type: string
  filter_by_domain:
    description: Only return instances in the provided domain.
    type: string
  filter_by_project:
    description: Only return instances in the provided project.
    type: string
  filter_by_vpc:
    description: Only return instances in the provided VPC.
    type: string
  filter_by_tags:
    description: Only return instances with the provided list of tags (key-value pairs).
    version_added: 3.1.0
    type: list
    elements: dict
    suboptions:
      key:
        description: Tag key to filter by.
        type: string
      value:
        description: Tag value to filter by.
        type: string

extends_documentation_fragment:
  - constructed
  - ngine_io.cloudstack.cloudstack
  - ngine_io.cloudstack.cloudstack_environment
"""

# TODO: plugin should work as 'cloudstack' only
EXAMPLES = """
# inventory_cloudstack.yml file in YAML format
# Example command line: ansible-inventory --list -i cloudstack-instances.yml
plugin: ngine_io.cloudstack.instance

# Use the default ip as ansible_host
hostname: v4_default_ip

# Return only instances related to the VPC vpc1 and in the zone EU, having tag mytag.
filter_by_vpc: vpc1
filter_by_zone: EU
filter_by_tags:
 - key: mytag
   value: mytagvalue

# Group instances with a disk_offering as storage
# Create a group dmz for instances connected to the dmz network
groups:
  storage: disk_offering is defined
  dmz: "'dmz' in networks"

# Group the instances by network, with net_network1 as name of the groups
# Group the instanes by custom tag sla, groups like sla_value for tag sla
keyed_groups:
  - prefix: net
    key: networks
  - prefix: sla
    key: tags.sla
"""

import re
from collections import Counter

from ansible import constants as C
from ansible.module_utils.basic import missing_required_lib
from ansible.plugins.inventory import AnsibleError, BaseInventoryPlugin, Constructable
from ansible.utils.unsafe_proxy import wrap_var

from ..module_utils.cloudstack import HAS_LIB_CS

try:
    from cs import CloudStack
except ImportError:
    pass


class InventoryModule(BaseInventoryPlugin, Constructable):
    """InventoryModule"""

    NAME = "ngine_io.cloudstack.instance"

    def __init__(self):
        super().__init__()
        if not HAS_LIB_CS:
            raise AnsibleError(missing_required_lib("cs"))
        self._cs = None

    def init_cs(self):

        # The configuration logic matches modules specification
        api_config = {
            "endpoint": self.get_option("api_url"),
            "key": self.get_option("api_key"),
            "secret": self.get_option("api_secret"),
            "timeout": self.get_option("api_timeout"),
            "method": self.get_option("api_http_method"),
            "verify": self.get_option("api_verify_ssl_cert"),
        }

        self._cs = CloudStack(**api_config)

    @property
    def cs(self):
        return self._cs

    def query_api(self, command, **args):
        res = getattr(self.cs, command)(**args)

        if "errortext" in res:
            raise AnsibleError(res["errortext"])

        return res

    def verify_file(self, path):
        """return true/false if this is possibly a valid file for this plugin to consume"""
        valid = False
        if super(InventoryModule, self).verify_file(path):
            # base class verifies that file exists and is readable by current user
            if path.endswith(("cloudstack-instances.yaml", "cloudstack-instances.yml")):
                valid = True
        return valid

    def add_filter(self, args, filter_option, query, arg):
        # is there a value to filter by? we will search with it
        search = self.get_option("filter_by_" + filter_option)
        if search:
            found = False
            # we return all items related to the query involved in the filtering
            result = self.query_api(query, listItems=True)
            for item in result[filter_option]:
                # if we find the searched value as either an id or a name
                if search in [item["id"], item["name"]]:
                    # we add the corresponding filter as query argument
                    args[arg] = item["id"]
                    found = True
            if not found:
                raise AnsibleError("Could not apply filter_by_{fo}. No {fo} with id or name {s} found".format(fo=filter_option, s=search))

        return args

    def get_filters(self):
        # Filtering as supported by ACS goes here
        args = {
            "tags": self.get_option("filter_by_tags"),
            "fetch_list": True,
        }

        if self.get_option("filter_by_project"):
            if self.get_option("filter_by_project") == "-1":
                # if the project is set to -1, we want to get all instances of any project
                args["projectid"] = "-1"
            else:
                self.add_filter(args, "project", "listProjects", "projectid")
        self.add_filter(args, "domain", "listDomains", "domainid")
        self.add_filter(args, "zone", "listZones", "zoneid")
        self.add_filter(args, "vpc", "listVPCs", "vpcid")

        return args

    # Takes 'instance' object as returned from ACS and returns 'instance' object as returned by this inventory plugin.
    # The data structure of this inventory has been designed according to the following criteria:
    # - do not duplicate/compete with Ansible instance facts
    # - do not duplicate/compete with Cloudstack facts modules
    # - hide internal ACS structures and identifiers
    # - if possible use similar naming to previous inventory script
    # - prefer non-existing attributes over null values
    # - populate the data required to group and filter instances
    def normalize_instance_data(self, instance):
        data = {
            "name": instance["name"],
            "hostname": instance.get("hostname") or instance["name"].lower(),
            "v4_default_ip": instance["nic"][0].get("ipaddress"),
            "zone": instance.get("zonename"),
            "domain": (instance.get("domain") or "").lower(),
            "account": instance.get("account"),
            "username": instance.get("username"),
            "template": instance.get("templatename"),
            "service_offering": instance.get("serviceofferingname"),
            "networks": [nic.get("networkname") for nic in instance["nic"]],
            "ha_enabled": instance.get("haenable"),
            "password_enabled": instance.get("passwordenabled"),
            "hypervisor": (instance.get("hypervisor") or "").lower(),
            "cpu_speed": instance.get("cpuspeed"),
            "cpu_number": instance.get("cpunumber"),
            "memory": instance.get("memory"),
            "dynamically_scalable": instance.get("isdynamicallyscalable"),
            "state": instance.get("state"),
            "cpu_usage": instance.get("cpuused"),
            "created": instance.get("created"),
        }
        if instance.get("publicip"):
            data["v4_public_ip"] = instance["publicip"]
        if instance.get("project"):
            data["project"] = instance["project"]
        if instance.get("group"):
            data["group"] = instance["group"]
        if instance.get("tags"):
            data["tags"] = {tag["key"]: tag.get("value") for tag in instance["tags"]}
        if "diskofferingname" in instance:
            data["disk_offering"] = instance["diskofferingname"]
        if instance.get("affinitygroup"):
            data["affinity_groups"] = [ag["name"] for ag in instance["affinitygroup"]]

        # Values are controlled by CloudStack users, never evaluate them as templates
        return wrap_var(data)

    def parse(self, inventory, loader, path, cache=False):

        # call base method to ensure properties are available for use with other helper methods
        super(InventoryModule, self).parse(inventory, loader, path, cache)

        # This is the inventory Config
        self._read_config_data(path)

        # We Initialize the query_api
        self.init_cs()

        # All Hosts from
        self.inventory.add_group("cloudstack")

        # The ansible_host preference
        hostname_preference = self.get_option("hostname")

        # Retrieve the filtered list of instances
        instances = self.query_api("listVirtualMachines", **self.get_filters())

        # Names are not unique in CloudStack, count them by id as paging may return an instance twice
        name_count = Counter(name for _id, name in {(i["id"], i["name"]) for i in instances})

        # Groups which may be created below are reserved as well, even if no instance matches
        reserved = set(C.LOCALHOST).union(self._sanitize_group_name(group) for group in self.get_option("groups") or {})

        added = set()
        try:
            for instance in instances:

                # Names are chosen by CloudStack users: variables of a host named like a group would be set for the whole group
                inventory_name = instance["name"]
                if not re.fullmatch(r"[\w.-]+", inventory_name) or inventory_name in self.inventory.groups or inventory_name in reserved:
                    self.display.warning("Skipping instance %r: invalid name, or name of an inventory group or localhost" % inventory_name)
                    continue
                if name_count[inventory_name] > 1:
                    self.display.warning("Skipping instance %r (%s): name is used by multiple instances" % (inventory_name, instance["id"]))
                    continue

                # we normalize the instance data
                instance = self.normalize_instance_data(instance)

                if inventory_name not in self.inventory.hosts:
                    added.add(inventory_name)
                self.inventory.add_host(inventory_name, group="cloudstack")

                for attribute, value in instance.items():
                    # Add all available attributes
                    self.inventory.set_variable(inventory_name, attribute, value)

                # set hostname preference
                self.inventory.set_variable(inventory_name, "ansible_host", instance[hostname_preference])

                # Use constructed if applicable
                strict = self.get_option("strict")

                # Composed variables
                self._set_composite_vars(self.get_option("compose"), instance, inventory_name, strict=strict)

                # Complex groups based on jinja2 conditionals, hosts that meet the conditional are added to group
                self._add_host_to_composed_groups(self.get_option("groups"), instance, inventory_name, strict=strict)

                # Create groups based on variable values and add the corresponding hosts to it
                self._add_host_to_keyed_groups(self.get_option("keyed_groups"), instance, inventory_name, strict=strict)
        except Exception:
            # Ansible would continue with the hosts added so far, a play could then target an instance instead of a missing group
            for inventory_name in added:
                self.inventory.remove_host(self.inventory.hosts[inventory_name])
            raise

        # Groups may have been created after a host with the same name, Ansible would then target the host instead of the group
        for inventory_name in added.intersection(self.inventory.groups):
            self.display.warning("Removing instance %r: name of an inventory group" % inventory_name)
            self.inventory.remove_host(self.inventory.hosts[inventory_name])
