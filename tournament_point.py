# ------ GA Programming -----
# 00000 00000부터 11111 11111까지 가장 큰 이진 정수를 GA로 찾기
# 탐색 중에 해집단의 해들이 일정 비율 동일하게 수렴하면 최적 해로 수렴했다고 판단하고 탐색을 종료하도록 설계
# ---------------------------

# 0 -> 0, 1-> 1, 10-> 2, 1101 -> 13

# ----- 제약사항 ------
# pandas 모듈 사용 금지
# random 모듈만 사용, 필요시 numpy 사용 가능
# [chromosome, fitness]로 구성된 list 타입의 해 사용: ["1010", 10]
# population 형태는 다음과 같이 list 타입으로 규정: [["1010", 10], ["0001", 1], ["0011", 3]]
# --------------------

import random # random한 chromosome 생성, 부모 선택, 교차 위치 선택, 변이 위치 선택 등에 사용

# ----- 수정 가능한 파라미터 -----

params = {'MUT': 0.5,  # MUT:변이확률(%)
    'END' : 0.9,  # 설정한 비율만큼 chromosome이 수렴하면 탐색을 멈추게 하는 파라미터 (%)
    'POP_SIZE' : 10,  # population size 10 ~ 100: 한 세대에서 유지되는 해의 개수
    'RANGE' : 10, # chromosome의 표현 범위, 만약 10이라면 00000 00000 ~ 11111 11111까지임, chromosome의 길이
    'NUM_OFFSPRING' : 5, # 한 세대에 발생하는 자식 chromosome의 수, 매 세대마다 자식 5개를 만듦
    # 원하는 파라미터는 여기에 삽입할 것
    'MAX_GEN': 1000}         # 무한루프 방지용 최대 세대 수
# ------------------------------

class GA(): #GA에 필요한 함수들 넣기
    def __init__(self, parameters):
        self.params = {}
        for key, value in parameters.items():
            self.params[key] = value

    def get_fitness(self, chromosome): #chromosome의 fitness를 계산하는 함수
        fitness = 0
        # todo: 이진수 -> 십진수로 변환하여 fitness 구하기
        fitness = 0
        for gene in chromosome:
            fitness = fitness * 2 + int(gene)
        return fitness

    def print_average_fitness(self, population): #population 전체의 평균 fitness를 출력하는 함수
        # todo: population의 평균 fitness를 출력

        total_fitness = 0

        for solution in population:
            total_fitness += solution[1]

        population_average_fitness = total_fitness / len(population)
        print("population 평균 fitness: {}".format(population_average_fitness))

    def sort_population(self, population):
        # todo: fitness를 기준으로 population을 내림차순 정렬하고 반환
        population.sort(key=lambda solution: solution[1], reverse=True)

        return population

    def selection_operater(self, population):
        # todo: 본인이 원하는 선택연산 구현(룰렛휠, 토너먼트, 순위 등), 선택압을 고려할 것, 한 쌍의 부모 chromosome 반환
        # 토너먼트 선택
        tournament_size = 3

        if len(population) < tournament_size:
            tournament_size = len(population)

        # 엄마 chromosome 선택
        mom_candidates = random.sample(population, tournament_size)
        mom_candidates = self.sort_population(mom_candidates)
        mom_ch = mom_candidates[0][0]

        # 아빠 chromosome 선택
        dad_candidates = random.sample(population, tournament_size)
        dad_candidates = self.sort_population(dad_candidates)
        dad_ch = dad_candidates[0][0]

        return mom_ch, dad_ch

    def crossover_operater(self, mom_cho, dad_cho):
        # todo: 본인이 원하는 교차연산 구현(point, pmx 등), 자식해 반환
        # 1 point crossover 선택
        if len(mom_cho) <= 1:
            return mom_cho

        point = random.randint(1, len(mom_cho) - 1)

        offspring_cho = mom_cho[:point] + dad_cho[point:]

        return offspring_cho

    def mutation_operater(self, chromosome):        
        # todo: 변이가 결정되었다면 chromosome 안에서 랜덤하게 지정된 하나의 gene를 반대의 값(0->1, 1->0)으로 변이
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
        # todo: 생성된 자식해들(offsprings)을 이용하여 기존 해집단(population)의 해를 대치하여 새로운 해집단을 return
        result_population = population + offsprings

        result_population = self.sort_population(result_population)

        result_population = result_population[:self.params["POP_SIZE"]]

        return result_population

    def is_converged(self, population):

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

    # 해 탐색(GA) 함수
    def search(self):
        generation = 0
        population = []

        # 1. 초기화: 랜덤하게 해를 초기화
        for i in range(self.params["POP_SIZE"]):
            chromosome = ""

            for j in range(self.params["RANGE"]):
                chromosome += str(random.randint(0, 1))

            fitness = self.get_fitness(chromosome)

            population.append([chromosome, fitness])

        population = self.sort_population(population)

        print("initialzed population : \n", population, "\n\n")

        # 이진수 최대값 문제에서는 최적 fitness를 알 수 있다.
        # RANGE = 10이면 2^10 - 1 = 1023
        target_fitness = 2 ** self.params["RANGE"] - 1

        stop_reason = ""

        while 1:
            generation += 1

            # 자식 리스트는 한 세대가 시작될 때 한 번만 초기화해야 한다.
            offsprings = []

            for i in range(self.params["NUM_OFFSPRING"]):

                # 2. 선택 연산
                mom_ch, dad_ch = self.selection_operater(population)

                # 3. 교차 연산
                offspring_ch = self.crossover_operater(mom_ch, dad_ch)

                # 4. 변이 연산
                # MUT가 0.5이면 50% 확률로 변이한다.
                # 혹시 MUT를 50처럼 넣어도 50%로 처리되도록 보정한다.
                mut_rate = self.params["MUT"]

                if mut_rate > 1:
                    mut_rate = mut_rate / 100

                if random.random() < mut_rate:
                    offspring_ch = self.mutation_operater(offspring_ch)

                # 자식 chromosome의 fitness 계산
                offspring_fitness = self.get_fitness(offspring_ch)

                # population 규칙에 맞게 [chromosome, fitness] 형태로 저장
                offsprings.append([offspring_ch, offspring_fitness])

            # 5. 대치 연산
            population = self.replacement_operator(population, offsprings)

            print("generation: {}".format(generation), end="\t")
            self.print_average_fitness(population)

            # 6-1. 최적해를 발견한 경우 종료
            if population[0][1] == target_fitness:
                stop_reason = "최적해 발견"
                break

            # 6-2. population이 END 비율만큼 같은 chromosome으로 수렴한 경우 종료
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