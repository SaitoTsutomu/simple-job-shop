from simple_job_shop import solve_flow_shop, solve_job_shop


class TestSolveFlowShop:
    """solve_flow_shopのテスト"""

    @classmethod
    def test_2job(cls) -> None:
        """フローショップ問題のテスト"""
        # Arrange
        time_list = [[3, 2], [2, 4]]

        # Act
        result = solve_flow_shop(time_list)

        # Assert
        assert result is not None
        assert result.makespan == 8
        assert result.start_list == [[2, 6], [0, 2]]

    @classmethod
    def test_solve_flow_shop_single_job(cls) -> None:
        """フローショップ問題: 1ジョブのテスト"""
        # Arrange
        time_list = [[5, 3, 2]]

        # Act
        result = solve_flow_shop(time_list)

        # Assert
        assert result is not None
        assert result.makespan == 10
        assert result.start_list == [[0, 5, 8]]


class TestSolveJobShop:
    """solve_job_shopのテスト"""

    @classmethod
    def test_solve_job_shop(cls) -> None:
        """ジョブショップ問題のテスト"""
        # Arrange
        id_list = [[0, 1], [1, 0]]
        time_list = [[3, 2], [2, 4]]

        # Act
        result = solve_job_shop(id_list, time_list)

        # Assert
        assert result is not None
        assert result.makespan == 7
        assert result.start_list == [[0, 3], [0, 3]]

    @classmethod
    def test_solve_job_shop_single_job(cls) -> None:
        """ジョブショップ問題: 1ジョブのテスト"""
        # Arrange
        id_list = [[0, 1, 2]]
        time_list = [[5, 3, 2]]

        # Act
        result = solve_job_shop(id_list, time_list)

        # Assert
        assert result is not None
        assert result.makespan == 10
        assert result.start_list == [[0, 5, 8]]

    @classmethod
    def test_solve_flow_shop_empty(cls) -> None:
        """フローショップ問題: 空のテストケース"""
        # Arrange
        time_list = [[]]

        # Act
        result = solve_flow_shop(time_list)

        # Assert
        assert result is None
