# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
#
# See LICENSE for more details.
#
# Copyright (c) 2026 ScyllaDB

"""`instance_provision_loader` provisions the AWS loaders apart from the rest of the run."""

import pytest

from sdcm.cluster_aws import LoaderSetAWS, MonitorSetAWS, ScyllaAWSCluster
from sdcm.sct_provision.aws.cluster import DBCluster, LoaderCluster, MonitoringCluster


@pytest.mark.parametrize(
    "role_provision, expected",
    [
        pytest.param("on_demand", "on_demand", id="on_demand"),
        # The upfront path requests a single spot instance per node, so spot_fleet means spot there.
        pytest.param("spot_fleet", "spot", id="spot_fleet"),
        pytest.param(None, "spot", id="unset-follows-instance_provision"),
    ],
)
def test_upfront_loaders_use_instance_provision_loader(role_provision, expected):
    params = {"instance_provision": "spot_fleet", "instance_provision_loader": role_provision}
    assert LoaderCluster.model_construct(params=params)._instance_provision == expected


@pytest.mark.parametrize("cluster_class", [DBCluster, MonitoringCluster])
def test_upfront_db_nodes_and_monitor_ignore_instance_provision_loader(cluster_class):
    params = {"instance_provision": "on_demand", "instance_provision_loader": "spot"}
    assert cluster_class.model_construct(params=params)._instance_provision == "on_demand"


@pytest.mark.parametrize(
    "role_provision, expected",
    [
        pytest.param("on_demand", "on_demand", id="on_demand"),
        pytest.param(None, "spot_fleet", id="unset-follows-instance_provision"),
    ],
)
def test_loaders_created_by_the_test_use_instance_provision_loader(role_provision, expected):
    params = {"instance_provision": "spot_fleet", "instance_provision_loader": role_provision}
    assert object.__new__(LoaderSetAWS)._initial_instance_provision(params) == expected


@pytest.mark.parametrize("cluster_class", [ScyllaAWSCluster, MonitorSetAWS])
def test_db_nodes_and_monitor_created_by_the_test_ignore_instance_provision_loader(cluster_class):
    params = {"instance_provision": "spot_fleet", "instance_provision_loader": "on_demand"}
    assert object.__new__(cluster_class)._initial_instance_provision(params) == "spot_fleet"
