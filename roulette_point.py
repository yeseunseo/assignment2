# ------ GA Programming -----
# 00000 00000부터 11111 11111까지 가장 큰 이진 정수를 GA로 찾기
# Roulette Wheel Selection + 1-point Crossover 버전
# ---------------------------

import random


# ----- 수정 가능한 파라미터 -----

params = {
    'MUT': 0.5,              # 변이확률. 0.5이면 50%
    'END': 0.9,              # population 중 같은 chromosome 비율이 0.9 이상이면 종료
    'POP_SIZE': 10,          # population size
    'RANGE': 10,             # chromosome 길이. 10이면 0000000000 ~ 1111111111
    'NUM_OFFSPRING': 5,      # 한 세대에 발생하는 자식 chromosome 수
    'MAX_GEN': 1000          # 무한루프 방지용 최대 세대 수
}

# ------------------------------


class GA():
    def __init__(self, parameters):
        self.params = {}

        for key, value in parameters.items():
            self.params[key] = value

    def get_fitness(self, chromosome):
        """
        이진수 chromosome을 십진수로 변환하여 fitness로 사용한다.

        예:
        "0"    -> 0
        "1"    -> 1
        "10"   -> 2
        "1101" -> 13
        """

        fitness = 0

        for gene in chromosome:
            fitness = fitness * 2 + int(gene)

        return fitness

    def print_average_fitness(self, population):
        """
        population의 평균 fitness를 출력한다.
        """

        total_fitness = 0

        for solution in population:
            total_fitness += solution[1]

        population_average_fitness = total_fitness / len(population)

        print("population 평균 fitness: {}".format(population_average_fitness))

    def sort_population(self, population):
        """
        fitness 기준으로 population을 내림차순 정렬한다.
        fitness가 클수록 좋은 해이다.
        """

        population.sort(key=lambda solution: solution[1], reverse=True)

        return population

    def selection_operater(self, population):
        """
        Roulette Wheel Selection

        fitness가 높은 chromosome일수록 부모로 선택될 확률이 높다.

        예:
        A fitness = 10
        B fitness = 30
        C fitness = 60

        전체 fitness = 100

        A 선택 확률 = 10 / 100 = 10%
        B 선택 확률 = 30 / 100 = 30%
        C 선택 확률 = 60 / 100 = 60%
        """

        total_fitness = 0

        for solution in population:
            total_fitness += solution[1]

        def select_one_parent():
            """
            부모 chromosome 하나를 룰렛휠 방식으로 선택한다.
            """

            # 모든 fitness가 0이면 룰렛휠 계산이 불가능하므로 랜덤 선택
            if total_fitness == 0:
                selected_solution = random.choice(population)
                return selected_solution[0]

            pick = random.random() * total_fitness

            current_sum = 0

            for solution in population:
                current_sum += solution[1]

                if current_sum >= pick:
                    return solution[0]

            # 부동소수점 오차 방지용
            return population[-1][0]

        mom_ch = select_one_parent()
        dad_ch = select_one_parent()

        return mom_ch, dad_ch

    def crossover_operater(self, mom_cho, dad_cho):
        """
        1-point crossover

        부모 chromosome 두 개를 받아서 자식 chromosome 하나를 만든다.

        예:
        mom   = "1111100000"
        dad   = "0000011111"
        point = 5

        child = mom[:5] + dad[5:]
              = "11111" + "11111"
              = "1111111111"
        """

        if len(mom_cho) <= 1:
            return mom_cho

        point = random.randint(1, len(mom_cho) - 1)

        offspring_cho = mom_cho[:point] + dad_cho[point:]

        return offspring_cho

    def mutation_operater(self, chromosome):
        """
        Bit Flip Mutation

        chromosome 안에서 랜덤하게 하나의 gene을 선택하여 반전한다.

        0 -> 1
        1 -> 0
        """

        gene_index = random.randrange(len(chromosome))

        if chromosome[gene_index] == "0":
            changed_gene = "1"
        else:
            changed_gene = "0"

        result_chromosome = (
            chromosome[:gene_index]
            + changed_gene
            + chromosome[gene_index + 1:]
        )

        return result_chromosome

    def replacement_operator(self, population, offsprings):
        """
        기존 population과 offspring을 합친 뒤,
        fitness 기준 상위 POP_SIZE개만 남긴다.

        좋은 해를 보존하는 elitist replacement 방식이다.
        """

        result_population = population + offsprings

        result_population = self.sort_population(result_population)

        result_population = result_population[:self.params["POP_SIZE"]]

        return result_population

    def is_converged(self, population):
        """
        population 중 같은 chromosome의 비율이 END 이상이면 True를 반환한다.

        예:
        POP_SIZE = 10
        END = 0.9

        같은 chromosome이 9개 이상이면 수렴했다고 판단한다.
        """

        chromosome_count = {}

        for solution in population:
            chromosome = solution[0]

            if chromosome not in chromosome_count:
                chromosome_count[chromosome] = 0

            chromosome_count[chromosome] += 1

        max_same_count = max(chromosome_count.values())

        convergence_ratio = max_same_count / len(population)

        if convergence_ratio >= self.params["END"]:
            return True
        else:
            return False

    def search(self):
        generation = 0
        population = []

        # 1. 초기화: 랜덤하게 초기 population 생성
        for i in range(self.params["POP_SIZE"]):
            chromosome = ""

            for j in range(self.params["RANGE"]):
                chromosome += str(random.randint(0, 1))

            fitness = self.get_fitness(chromosome)

            population.append([chromosome, fitness])

        population = self.sort_population(population)

        print("initialzed population : \n", population, "\n\n")

        # 이진수 최대값 문제에서는 최적 fitness를 알 수 있다.
        # RANGE = 10이면 최적해는 1111111111, fitness는 1023
        target_fitness = 2 ** self.params["RANGE"] - 1

        stop_reason = ""

        while 1:
            generation += 1

            # 자식 리스트는 한 세대가 시작될 때 한 번만 초기화해야 한다.
            offsprings = []

            for i in range(self.params["NUM_OFFSPRING"]):

                # 2. 선택 연산: Roulette Wheel Selection
                mom_ch, dad_ch = self.selection_operater(population)

                # 3. 교차 연산: 1-point Crossover
                offspring_ch = self.crossover_operater(mom_ch, dad_ch)

                # 4. 변이 연산: Bit Flip Mutation
                mut_rate = self.params["MUT"]

                # MUT를 50처럼 넣으면 50%로 해석되도록 처리
                if mut_rate > 1:
                    mut_rate = mut_rate / 100

                if random.random() < mut_rate:
                    offspring_ch = self.mutation_operater(offspring_ch)

                # offspring도 반드시 [chromosome, fitness] 형태로 저장
                offspring_fitness = self.get_fitness(offspring_ch)

                offsprings.append([offspring_ch, offspring_fitness])

            # 5. 대치 연산
            population = self.replacement_operator(population, offsprings)

            print("generation: {}".format(generation), end="\t")
            self.print_average_fitness(population)

            # 6-1. 최적해 발견 시 종료
            if population[0][1] == target_fitness:
                stop_reason = "최적해 발견"
                break

            # 6-2. population 수렴 시 종료
            if self.is_converged(population):
                stop_reason = "수렴 조건 만족"
                break

            # 6-3. 무한루프 방지
            if generation >= self.params["MAX_GEN"]:
                stop_reason = "최대 세대 수 도달"
                break

        population = self.sort_population(population)

        print(
            "탐색이 완료되었습니다."
            "\t 종료 사유: {},"
            "\t 최종 세대수: {},"
            "\t 최종 해: {},"
            "\t 최종 적합도: {}".format(
                stop_reason,
                generation,
                population[0][0],
                population[0][1]
            )
        )


if __name__ == "__main__":
    ga = GA(params)
    ga.search()